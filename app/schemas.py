"""Shapes of the data the API accepts. Pydantic rejects anything that doesn't fit."""
from pydantic import BaseModel, Field


class Creds(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=100)


class StartIn(BaseModel):
    role: str = Field(min_length=2, max_length=120)
    level: str = Field(default="fresher", max_length=40)
    jd: str = Field(default="", max_length=6000)
    resume: str = Field(min_length=30, max_length=10000)
    total: int = Field(default=5, ge=3, le=10)


class AnswerIn(BaseModel):
    answer: str = Field(min_length=1, max_length=2000)
