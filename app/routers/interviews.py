"""Interview endpoints: upload resume, start, answer, history, report."""
import datetime as dt
import io

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pypdf import PdfReader
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Interview, Turn, User
from app.schemas import AnswerIn, StartIn
from app.security import current_user
from app.services.interviews import (
    make_report,
    next_question,
    owned_interview,
    score_answer,
    turns_of,
)

router = APIRouter(prefix="/api", tags=["interviews"])


@router.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...), user: User = Depends(current_user)):
    data = await file.read()
    if len(data) > 5_000_000:
        raise HTTPException(413, "PDF is too large (max 5 MB).")
    try:
        text = "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
    except Exception:
        raise HTTPException(422, "Could not read that PDF. Paste your resume text instead.")
    if len(text.strip()) < 30:
        raise HTTPException(422, "No text found in that PDF. Paste your resume text instead.")
    return {"text": text[:10000]}


@router.post("/interviews")
def start(body: StartIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    interview = Interview(
        user_id=user.id, role=body.role, level=body.level,
        jd=body.jd, resume=body.resume, total=body.total,
    )
    db.add(interview)
    db.flush()
    question = next_question(interview, [])
    db.add(Turn(interview_id=interview.id, user_id=user.id, question=question))
    db.commit()
    return {"id": interview.id, "total": interview.total, "question": question, "number": 1}


@router.post("/interviews/{interview_id}/answer")
def answer(interview_id: int, body: AnswerIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    interview = owned_interview(db, user.id, interview_id)
    if interview.status != "active":
        raise HTTPException(409, "This interview is already finished.")

    # Daily limit: count today's answered turns for this user
    today = dt.datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    used = db.scalar(
        select(func.count(Turn.id)).where(
            Turn.user_id == user.id, Turn.answer.is_not(None), Turn.created_at >= today
        )
    )
    if used >= settings.daily_limit:
        raise HTTPException(429, f"Daily limit of {settings.daily_limit} answers reached. Come back tomorrow.")

    turns = turns_of(db, interview_id)
    current = turns[-1]
    current.answer = body.answer
    current.score, current.feedback = score_answer(interview, current)
    result = {"score": current.score, "feedback": current.feedback}

    if len(turns) >= interview.total:
        interview.status, interview.report = "done", make_report(interview, turns)
        result["done"] = True
    else:
        question = next_question(interview, turns)
        db.add(Turn(interview_id=interview.id, user_id=user.id, question=question))
        result.update(done=False, question=question, number=len(turns) + 1)
    db.commit()
    return result


@router.get("/interviews")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(
        select(Interview).where(Interview.user_id == user.id).order_by(Interview.id.desc()).limit(30)
    )
    return [
        {"id": i.id, "role": i.role, "level": i.level, "status": i.status,
         "date": i.created_at.strftime("%d %b %Y")}
        for i in rows
    ]


@router.get("/interviews/{interview_id}")
def detail(interview_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    interview = owned_interview(db, user.id, interview_id)
    turns = turns_of(db, interview_id)
    return {
        "id": interview.id, "role": interview.role, "status": interview.status,
        "report": interview.report,
        "turns": [{"q": t.question, "a": t.answer, "score": t.score, "feedback": t.feedback} for t in turns],
    }
