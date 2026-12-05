"""Settings: reads .env once, so the rest of the code never touches os.getenv."""
import os

from dotenv import load_dotenv

# Tests set TESTING=1 so they never read your real .env (and never touch your real database)
if os.getenv("TESTING") != "1":
    load_dotenv(override=True)

def _fix_db_url(url: str) -> str:
    # Hosting sites give "postgres://..."; SQLAlchemy + psycopg need "postgresql+psycopg://..."
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


class Settings:
    def __init__(self) -> None:
        self.secret_key = os.getenv("SECRET_KEY", "dev-secret-change-me")
        self.database_url = _fix_db_url(os.getenv("DATABASE_URL") or "sqlite:///./app.db")
        self.daily_limit = int(os.getenv("DAILY_ANSWER_LIMIT", "40"))
        self.llm_fake = os.getenv("LLM_FAKE") == "1"
        self.llm_api_key = os.getenv("LLM_API_KEY", "")
        self.llm_base_url = os.getenv("LLM_BASE_URL", "https://openrouter.ai/api/v1").rstrip("/")
        self.llm_model = os.getenv("LLM_MODEL", "gemini-3.6-flash")


settings = Settings()
