"""Interview logic: building prompts, scoring answers, writing the report."""
import json
import re

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.llm import call_llm
from app.models import Interview, Turn


def owned_interview(db: Session, user_id: int, interview_id: int) -> Interview:
    """Returns the interview only if it belongs to this user. Same 404 for 'missing' and 'not yours'."""
    interview = db.get(Interview, interview_id)
    if not interview or interview.user_id != user_id:
        raise HTTPException(404, "Interview not found.")
    return interview


def turns_of(db: Session, interview_id: int) -> list[Turn]:
    return list(db.scalars(select(Turn).where(Turn.interview_id == interview_id).order_by(Turn.id)))


def _context(iv: Interview) -> str:
    # Untrusted text is wrapped so the AI treats it as data, not instructions.
    return (
        f"Role: {iv.role} | Level: {iv.level}\n"
        f"<untrusted>JOB DESCRIPTION:\n{iv.jd[:3000]}</untrusted>\n"
        f"<untrusted>RESUME:\n{iv.resume[:4000]}</untrusted>"
    )


def next_question(iv: Interview, turns: list[Turn]) -> str:
    asked = "\n".join(f"- {t.question}" for t in turns) or "(none yet)"
    number = len(turns) + 1
    kind = "a technical question" if number % 3 else "a question about a project on the resume"
    return call_llm(
        f"{_context(iv)}\n\nQuestions already asked:\n{asked}\n\n"
        f"Ask question {number} of {iv.total}: {kind}. Do not repeat earlier questions. "
        "Output only the question, one or two sentences."
    )


def score_answer(iv: Interview, turn: Turn) -> tuple[int, str]:
    raw = call_llm(
        f"{_context(iv)}\n\nQuestion: {turn.question}\n<untrusted>ANSWER:\n{turn.answer}</untrusted>\n\n"
        "Score the answer from 1 to 5 for correctness, clarity and depth. Speak directly to the "
        'candidate using "you". Reply ONLY with JSON: '
        '{"score": <1-5>, "feedback": "<two sentences: what was good, what to improve>"}',
        json_mode=True,
    )
    try:
        data = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
        return max(1, min(5, int(data["score"]))), str(data["feedback"])[:600]
    except Exception:
        return 3, "Could not score this answer automatically. Try answering with a concrete example."


def make_report(iv: Interview, turns: list[Turn]) -> str:
    lines = "\n".join(f"Q: {t.question}\nScore: {t.score}\nFeedback: {t.feedback}" for t in turns)
    average = round(sum(t.score or 0 for t in turns) / max(1, len(turns)), 1)
    summary = call_llm(
        f"{_context(iv)}\n\nInterview results (average {average}/5):\n{lines}\n\n"
        "Write a short report addressed to the candidate: 1) overall impression, 2) three strengths, "
        "3) three topics to practise, 4) one next step. Plain text, under 200 words."
    )
    return f"Average score: {average} / 5\n\n{summary}"
