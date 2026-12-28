"""Seed the local SQLite database with sample movies, books, and games for easy testing."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import repository  # noqa: E402
from app.database import create_connection, init_db  # noqa: E402
from app.schemas import MediaCreate, MediaStatus, MediaType  # noqa: E402

SAMPLE_MEDIA: list[MediaCreate] = [
    MediaCreate(
        title="Dune",
        media_type=MediaType.BOOK,
        creator="Frank Herbert",
        release_year=1965,
        genre="Science Fiction",
        status=MediaStatus.COMPLETED,
        rating=9,
        notes="Rich political intrigue and ecological world-building.",
    ),
    MediaCreate(
        title="Interstellar",
        media_type=MediaType.MOVIE,
        creator="Christopher Nolan",
        release_year=2014,
        genre="Science Fiction",
        status=MediaStatus.COMPLETED,
        rating=10,
        notes="Unforgettable score by Hans Zimmer and emotional core.",
    ),
    MediaCreate(
        title="Hollow Knight",
        media_type=MediaType.GAME,
        creator="Team Cherry",
        release_year=2017,
        genre="Metroidvania",
        status=MediaStatus.IN_PROGRESS,
        rating=9,
        notes="Tight combat and atmospheric hand-drawn art.",
    ),
    MediaCreate(
        title="Atomic Habits",
        media_type=MediaType.BOOK,
        creator="James Clear",
        release_year=2018,
        genre="Non-Fiction",
        status=MediaStatus.PLANNED,
        rating=None,
        notes="Recommended for building better daily routines.",
    ),
    MediaCreate(
        title="Spirited Away",
        media_type=MediaType.MOVIE,
        creator="Hayao Miyazaki",
        release_year=2001,
        genre="Animation",
        status=MediaStatus.COMPLETED,
        rating=10,
        notes="Timeless Studio Ghibli masterpiece.",
    ),
]


def main() -> None:
    """Initialize SQLite and insert sample items if the database is currently empty."""
    init_db()
    conn = create_connection()
    try:
        existing = repository.list_media(conn)
        if existing:
            print(f"Database already contains {len(existing)} item(s); skipping seed.")
            return

        for item in SAMPLE_MEDIA:
            repository.create_media(conn, item)

        print(f"Seeded {len(SAMPLE_MEDIA)} sample media items into the database.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
