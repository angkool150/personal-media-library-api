"""SQLite database configuration, connection handling, and schema initialization."""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Generator
from pathlib import Path

# Project root directory (parent of the `app/` package)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "media_library.db"


def get_database_path() -> Path:
    """Resolve the active SQLite database file path.

    Reads the `DATABASE_PATH` environment variable when set (used by tests and
    custom deployments), otherwise defaults to `<project_root>/data/media_library.db`.
    """
    env_path = os.getenv("DATABASE_PATH")
    if env_path:
        return Path(env_path)
    return DEFAULT_DB_PATH


def create_connection(db_path: Path | None = None) -> sqlite3.Connection:
    """Open a SQLite connection configured to return dict-like Row objects."""
    target_path = db_path or get_database_path()
    target_path.parent.mkdir(parents=True, exist_ok=True)

    # `check_same_thread=False` allows FastAPI's threadpool workers to use the
    # connection safely within the scope of a single request.
    conn = sqlite3.connect(str(target_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | None = None) -> None:
    """Create database tables if they do not already exist."""
    conn = create_connection(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS media_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                media_type TEXT NOT NULL CHECK (media_type IN ('movie', 'book', 'game')),
                creator TEXT NOT NULL,
                release_year INTEGER CHECK (
                    release_year IS NULL OR (release_year >= 1000 AND release_year <= 2100)
                ),
                genre TEXT,
                status TEXT NOT NULL DEFAULT 'planned' CHECK (
                    status IN ('planned', 'in_progress', 'completed', 'dropped')
                ),
                rating INTEGER CHECK (
                    rating IS NULL OR (rating >= 1 AND rating <= 10)
                ),
                notes TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_db() -> Generator[sqlite3.Connection, None, None]:
    """FastAPI dependency that yields a request-scoped SQLite connection."""
    conn = create_connection()
    try:
        yield conn
    finally:
        conn.close()
