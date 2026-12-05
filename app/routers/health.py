"""Health checks used by hosting sites and uptime monitors."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health():
    """Is the app process alive?"""
    return {"ok": True}


@router.get("/ready")
def ready(db: Session = Depends(get_db)):
    """Is the app AND its database working?"""
    db.execute(select(1))
    return {"ready": True}
