"""App entry point: creates the app and plugs in the routers."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import models  # noqa: F401  (importing registers the tables)
from app.database import Base, engine
from app.routers import auth, health, interviews

BASE_DIR = Path(__file__).resolve().parent.parent

Base.metadata.create_all(engine)

app = FastAPI(title="AI Interviewer", docs_url=None, redoc_url=None)
app.include_router(auth.router)
app.include_router(interviews.router)
app.include_router(health.router)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(BASE_DIR / "static" / "index.html")
