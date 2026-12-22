import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


def env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


GROQ_API_KEY = env("GROQ_API_KEY")
GROQ_MODEL = env("GROQ_MODEL", "llama-3.3-70b-versatile")
BEYOND_PRESENCE_AGENT_ID = env("BEYOND_PRESENCE_AGENT_ID")
MAX_UPLOAD_MB = int(env("MAX_UPLOAD_MB", "5"))
MAX_PDF_PAGES = int(env("MAX_PDF_PAGES", "100"))
DATABASE_PATH = BASE_DIR / env("DATABASE_PATH", "interviewer.db")
UPLOAD_DIR = BASE_DIR / env("UPLOAD_DIR", "uploads")
CORS_ORIGINS = [item.strip() for item in env(
    "CORS_ORIGINS",
    "http://localhost:8000,http://127.0.0.1:8000",
).split(",") if item.strip()]

