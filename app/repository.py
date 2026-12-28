"""SQLite repository layer encapsulating all CRUD SQL queries for media items."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from typing import Any, Optional

from app.schemas import MediaCreate, MediaPatch, MediaStatus, MediaType, MediaUpdate


def _utc_now_iso() -> str:
    """Return the current UTC timestamp formatted as an ISO-8601 string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert a sqlite3.Row record into a plain Python dictionary."""
    return dict(row)


def create_media(conn: sqlite3.Connection, payload: MediaCreate) -> dict[str, Any]:
    """Insert a new media item into SQLite and return the created record."""
    now = _utc_now_iso()
    cursor = conn.execute(
        """
        INSERT INTO media_items (
            title, media_type, creator, release_year, genre,
            status, rating, notes, created_at, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            payload.title,
            payload.media_type.value,
            payload.creator,
            payload.release_year,
            payload.genre,
            payload.status.value,
            payload.rating,
            payload.notes,
            now,
            now,
        ),
    )
    conn.commit()
    created = get_media_by_id(conn, int(cursor.lastrowid))
    assert created is not None  # Inserted row must exist immediately after commit
    return created


def list_media(
    conn: sqlite3.Connection,
    *,
    media_type: Optional[MediaType] = None,
    status: Optional[MediaStatus] = None,
    genre: Optional[str] = None,
    min_rating: Optional[int] = None,
    search: Optional[str] = None,
) -> list[dict[str, Any]]:
    """Query media items with optional filters, ordered from newest to oldest."""
    conditions: list[str] = []
    params: list[Any] = []

    if media_type is not None:
        conditions.append("media_type = ?")
        params.append(media_type.value)

    if status is not None:
        conditions.append("status = ?")
        params.append(status.value)

    if genre is not None and genre.strip():
        conditions.append("LOWER(genre) = LOWER(?)")
        params.append(genre.strip())

    if min_rating is not None:
        conditions.append("rating >= ?")
        params.append(min_rating)

    if search is not None and search.strip():
        pattern = f"%{search.strip()}%"
        conditions.append("(title LIKE ? OR creator LIKE ? OR notes LIKE ?)")
        params.extend([pattern, pattern, pattern])

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    query = f"SELECT * FROM media_items {where_clause} ORDER BY id DESC"

    rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]


def get_media_by_id(conn: sqlite3.Connection, media_id: int) -> Optional[dict[str, Any]]:
    """Retrieve a single media item by its primary key, or None if not found."""
    row = conn.execute("SELECT * FROM media_items WHERE id = ?", (media_id,)).fetchone()
    return _row_to_dict(row) if row is not None else None


def replace_media(
    conn: sqlite3.Connection, media_id: int, payload: MediaUpdate
) -> Optional[dict[str, Any]]:
    """Replace all mutable fields of an existing media item (PUT semantics)."""
    existing = get_media_by_id(conn, media_id)
    if existing is None:
        return None

    now = _utc_now_iso()
    conn.execute(
        """
        UPDATE media_items
        SET title = ?,
            media_type = ?,
            creator = ?,
            release_year = ?,
            genre = ?,
            status = ?,
            rating = ?,
            notes = ?,
            updated_at = ?
        WHERE id = ?
        """,
        (
            payload.title,
            payload.media_type.value,
            payload.creator,
            payload.release_year,
            payload.genre,
            payload.status.value,
            payload.rating,
            payload.notes,
            now,
            media_id,
        ),
    )
    conn.commit()
    return get_media_by_id(conn, media_id)


def patch_media(
    conn: sqlite3.Connection, media_id: int, payload: MediaPatch
) -> Optional[dict[str, Any]]:
    """Update only the fields explicitly supplied in a PATCH request."""
    existing = get_media_by_id(conn, media_id)
    if existing is None:
        return None

    # Only modify columns included in the client payload; untouched fields remain intact.
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        return existing

    # Convert Enum values into their underlying strings for SQLite storage.
    if "media_type" in updates and isinstance(updates["media_type"], MediaType):
        updates["media_type"] = updates["media_type"].value
    if "status" in updates and isinstance(updates["status"], MediaStatus):
        updates["status"] = updates["status"].value

    updates["updated_at"] = _utc_now_iso()

    # Column names come strictly from the validated Pydantic schema fields.
    assignments = ", ".join(f"{column} = ?" for column in updates)
    params = list(updates.values()) + [media_id]

    conn.execute(f"UPDATE media_items SET {assignments} WHERE id = ?", params)
    conn.commit()
    return get_media_by_id(conn, media_id)


def delete_media(conn: sqlite3.Connection, media_id: int) -> bool:
    """Delete a media item by ID. Returns True if a row was removed, False otherwise."""
    cursor = conn.execute("DELETE FROM media_items WHERE id = ?", (media_id,))
    conn.commit()
    return cursor.rowcount > 0
