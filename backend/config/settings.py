"""App settings.

WHAT: all configuration values in one class.
WHY : secrets and URLs must not be hard-coded across files; changing them in
      one place (or in .env) is safer and easier.
HOW : values are read from the .env file / environment variables; if missing,
      a safe local default is used.
"""
import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]   # project root (folder that holds backend/ and frontend/)
load_dotenv(ROOT / ".env")                   # copies values from .env into os.environ


class Config:
    # Used by Flask to sign session data.
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-key-change-me-0123456789")
    # Used to sign login tokens; if someone knew it they could fake tokens -> keep it secret.
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-only-jwt-secret-change-me-0123456789")
    # How long a login lasts. The library default is only 15 minutes, which logs people out mid-demo.
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    # SQLite file inside instance/ (requirement: SQLite only).
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL", f"sqlite:///{(ROOT / 'instance' / 'tma.db').as_posix()}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False   # turns off an unused, memory-hungry feature
    # Redis: used for caching and as the Celery job queue.
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    # How long cached trek data lives before Redis deletes it automatically (requirement: expiry).
    CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "300"))
    # Email (SMTP): used by Celery jobs to send the daily reminder and the monthly
    # admin report. Left blank, sending is skipped (see services/mailer.py).
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM = os.getenv("SMTP_FROM", "") or SMTP_USERNAME
