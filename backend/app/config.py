from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "app.db"
DATABASE_URL = f"sqlite+pysqlite:///{DB_PATH}"
CHROMA_DIR = DATA_DIR / "chroma"

# External service keys (set in environment for production).
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyB63ns6Q8pW9NZC9-6n9fKVVDIk-6amZDo")
GEMINI_TEXT_MODEL = os.getenv("GEMINI_TEXT_MODEL", "gemini-flash-latest")
GEMINI_EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
SEMANTIC_SCHOLAR_API_KEY = os.getenv("SEMANTIC_SCHOLAR_API_KEY", "")
