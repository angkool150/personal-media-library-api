"""Unit tests for the Personal Media Library REST API (/api/v1/media).

Each test runs against an isolated temporary SQLite database so tests are fast,
deterministic, and never modify local development data.
"""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    """Create a FastAPI TestClient wired to a fresh temporary SQLite database."""
    test_db = tmp_path / "test_media_library.db"
    monkeypatch.setenv("DATABASE_PATH", str(test_db))

    with TestClient(app) as test_client:
        yield test_client


def _sample_book_payload() -> dict:
    """Return a valid media creation payload for reuse across tests."""
    return {
        "title": "Dune",
        "media_type": "book",
        "creator": "Frank Herbert",
        "release_year": 1965,
        "genre": "Science Fiction",
        "status": "completed",
        "rating": 9,
        "notes": "Classic sci-fi world-building.",
    }


def test_health_check_returns_200(client: TestClient) -> None:
    """GET /api/v1/health should report service availability."""
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "Personal Media Library API",
        "version": "1.0.0",
    }


def test_create_media_item_returns_201(client: TestClient) -> None:
    """POST /api/v1/media should persist a valid media item and return 201 Created."""
    payload = _sample_book_payload()
    response = client.post("/api/v1/media", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Dune"
    assert data["media_type"] == "book"
    assert data["creator"] == "Frank Herbert"
    assert data["rating"] == 9
    assert data["created_at"].endswith("Z")
    assert data["updated_at"].endswith("Z")


def test_create_media_item_validation_error_returns_400(client: TestClient) -> None:
    """POST /api/v1/media with missing required fields or invalid rating should return 400."""
    invalid_payload = {
        "title": "   ",  # Blank required title
        "media_type": "podcast",  # Unsupported category
        "rating": 15,  # Exceeds 1-10 range
    }
    response = client.post("/api/v1/media", json=invalid_payload)

    assert response.status_code == 400
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert len(body["error"]["details"]) >= 3


def test_list_and_filter_media_items(client: TestClient) -> None:
    """GET /api/v1/media should return all items and support query parameter filtering."""
    client.post("/api/v1/media", json=_sample_book_payload())
    client.post(
        "/api/v1/media",
        json={
            "title": "Interstellar",
            "media_type": "movie",
            "creator": "Christopher Nolan",
            "release_year": 2014,
            "genre": "Science Fiction",
            "status": "completed",
            "rating": 10,
        },
    )
    client.post(
        "/api/v1/media",
        json={
            "title": "Hollow Knight",
            "media_type": "game",
            "creator": "Team Cherry",
            "release_year": 2017,
            "genre": "Metroidvania",
            "status": "in_progress",
            "rating": 8,
        },
    )

    # List all items
    all_resp = client.get("/api/v1/media")
    assert all_resp.status_code == 200
    assert all_resp.json()["total"] == 3

    # Filter by media_type
    movies_resp = client.get("/api/v1/media", params={"media_type": "movie"})
    assert movies_resp.status_code == 200
    assert movies_resp.json()["total"] == 1
    assert movies_resp.json()["items"][0]["title"] == "Interstellar"

    # Filter by min_rating and status
    top_completed = client.get("/api/v1/media", params={"status": "completed", "min_rating": 10})
    assert top_completed.status_code == 200
    assert top_completed.json()["total"] == 1
    assert top_completed.json()["items"][0]["title"] == "Interstellar"

    # Keyword search across title/creator/notes
    search_resp = client.get("/api/v1/media", params={"search": "Cherry"})
    assert search_resp.status_code == 200
    assert search_resp.json()["total"] == 1
    assert search_resp.json()["items"][0]["title"] == "Hollow Knight"


def test_get_media_item_by_id_and_404(client: TestClient) -> None:
    """GET /api/v1/media/{id} should return 200 for existing items and 404 for unknown IDs."""
    created = client.post("/api/v1/media", json=_sample_book_payload()).json()

    found = client.get(f"/api/v1/media/{created['id']}")
    assert found.status_code == 200
    assert found.json()["title"] == "Dune"

    missing = client.get("/api/v1/media/9999")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"


def test_replace_media_item_with_put(client: TestClient) -> None:
    """PUT /api/v1/media/{id} should replace all mutable fields and return 200."""
    created = client.post("/api/v1/media", json=_sample_book_payload()).json()

    replacement = {
        "title": "Dune: Part One",
        "media_type": "movie",
        "creator": "Denis Villeneuve",
        "release_year": 2021,
        "genre": "Sci-Fi",
        "status": "completed",
        "rating": 10,
        "notes": "Amazing theatrical adaptation.",
    }
    response = client.put(f"/api/v1/media/{created['id']}", json=replacement)

    assert response.status_code == 200
    updated = response.json()
    assert updated["id"] == created["id"]
    assert updated["title"] == "Dune: Part One"
    assert updated["media_type"] == "movie"
    assert updated["creator"] == "Denis Villeneuve"
    assert updated["rating"] == 10

    # Putting to a non-existent ID should return 404
    missing = client.put("/api/v1/media/9999", json=replacement)
    assert missing.status_code == 404


def test_partial_update_media_item_with_patch(client: TestClient) -> None:
    """PATCH /api/v1/media/{id} should modify only provided fields and reject empty payloads."""
    created = client.post("/api/v1/media", json=_sample_book_payload()).json()

    patch_resp = client.patch(
        f"/api/v1/media/{created['id']}",
        json={"status": "in_progress", "rating": 10},
    )
    assert patch_resp.status_code == 200
    patched = patch_resp.json()
    assert patched["title"] == "Dune"  # Unchanged
    assert patched["creator"] == "Frank Herbert"  # Unchanged
    assert patched["status"] == "in_progress"  # Updated
    assert patched["rating"] == 10  # Updated

    # Empty PATCH payload should return 400 Bad Request
    empty_resp = client.patch(f"/api/v1/media/{created['id']}", json={})
    assert empty_resp.status_code == 400
    assert empty_resp.json()["error"]["code"] == "BAD_REQUEST"


def test_delete_media_item_returns_200_then_404(client: TestClient) -> None:
    """DELETE /api/v1/media/{id} should remove the item and return 404 on subsequent reads/deletes."""
    created = client.post("/api/v1/media", json=_sample_book_payload()).json()
    media_id = created["id"]

    delete_resp = client.delete(f"/api/v1/media/{media_id}")
    assert delete_resp.status_code == 200
    assert delete_resp.json() == {
        "message": "Media item deleted successfully.",
        "deleted_id": media_id,
    }

    # Confirm item is gone
    assert client.get(f"/api/v1/media/{media_id}").status_code == 404
    assert client.delete(f"/api/v1/media/{media_id}").status_code == 404


def test_openapi_spec_documents_400_and_404_without_422(client: TestClient) -> None:
    """GET /openapi.json should accurately document 400/404 responses and omit unused 422."""
    spec = client.get("/openapi.json").json()

    post_responses = spec["paths"]["/api/v1/media"]["post"]["responses"]
    assert "201" in post_responses
    assert "400" in post_responses
    assert "422" not in post_responses

    get_one_responses = spec["paths"]["/api/v1/media/{media_id}"]["get"]["responses"]
    assert "200" in get_one_responses
    assert "400" in get_one_responses
    assert "404" in get_one_responses
    assert "422" not in get_one_responses
