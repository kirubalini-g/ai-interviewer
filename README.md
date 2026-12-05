# AI Interviewer (MVP v0)

Practise interviews tailored to your resume and a job description. FastAPI + PostgreSQL/SQLite + a plain HTML/JS frontend, served by one service.

## Run locally
    python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env     # then fill LLM_API_KEY (or set LLM_FAKE=1 to test without AI)
    export $(grep -v '^#' .env | xargs)
    uvicorn app:app --reload   # open http://localhost:8000

## Features today
Register/login (JWT, bcrypt), resume PDF/text, role + level + job description, one question at a time, per-answer score and feedback, final report, history, daily answer limit, prompt-injection guard on untrusted text.

## Roadmap (13 layers)
Rate limiting with Redis, background worker, RAG over resume chunks (pgvector), caching, CI + evals, Sentry + logs, backups and runbook.
