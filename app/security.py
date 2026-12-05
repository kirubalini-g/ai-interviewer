"""Passwords and login badges (JWT)."""
import datetime as dt

import bcrypt
import jwt
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import User


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def make_token(user_id: int) -> str:
    expires = dt.datetime.utcnow() + dt.timedelta(days=7)
    return jwt.encode({"sub": str(user_id), "exp": expires}, settings.secret_key, algorithm="HS256")


def current_user(authorization: str = Header(default=""), db: Session = Depends(get_db)) -> User:
    """Used on every protected route: turns the login badge into a User, or says 401."""
    try:
        token = authorization.removeprefix("Bearer ")
        user_id = int(jwt.decode(token, settings.secret_key, algorithms=["HS256"])["sub"])
    except Exception:
        raise HTTPException(401, "Please log in again.")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(401, "Please log in again.")
    return user
