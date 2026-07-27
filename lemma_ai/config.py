"""
Centralised configuration for the Lemma Impressions AI application.

Environment variables (loaded from .env or shell):
    FLASK_HOST          — bind address         (default 0.0.0.0)
    FLASK_PORT          — port                  (default 5000)
    FLASK_DEBUG         — debug mode            (default 0)
    MAX_UPLOAD_MB       — upload limit in MB    (default 200)
    LOG_LEVEL           — logging level         (default INFO)
"""

from __future__ import annotations

import os
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent          # lemma_ai/
PROJECT_DIR = BASE_DIR.parent                       # AI-Agent/

# ── Flask ─────────────────────────────────────────────────────
FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
SECRET_KEY = os.getenv("SECRET_KEY", "lemma-ai-dev-key-change-me")

# ── Upload ────────────────────────────────────────────────────
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "200"))
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {".txt", ".log", ".csv"}

# ── Logging ───────────────────────────────────────────────────
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s — %(message)s"
