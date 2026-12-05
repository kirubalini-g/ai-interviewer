"""Runs before any test: points the app at a throwaway database, never your real one."""
import os
from pathlib import Path

os.environ["TESTING"] = "1"
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["LLM_FAKE"] = "1"
Path("test.db").unlink(missing_ok=True)  # fresh empty database for every test run