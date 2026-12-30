import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-6").strip()
DB_PATH = BASE_DIR / "data" / "resumes.db"


def has_api_key() -> bool:
    """Return True if a real-looking API key is set."""
    return ANTHROPIC_API_KEY.startswith("sk-ant-")