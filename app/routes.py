"""RESTful route handlers for the Personal Media Library API (/api/v1)."""

from __future__ import annotations

import sqlite3
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query, status

from app import repository
from app.database import get_db
from app.schemas import (
    DeleteResponse,
    ErrorResponse,
    HealthResponse,
    MediaCreate,
    MediaListResponse,
    MediaPatch,
    MediaResponse,
    MediaStatus,
    MediaType,
    MediaUpdate,
)

# Custom exceptions raised by routes and formatted uniformly by app/main.py
class NotFoundError(Exception):
    """Raised when a requested resource does not exist (maps to HTTP 404)."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class BadRequestError(Exception):
    """Raised when a request violates business rules (maps to HTTP 400)."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


# Reusable OpenAPI error documentation blocks so Swagger UI displays exact shapes
BAD_REQUEST_RESPONSE = {
    "model": ErrorResponse,
    "description": "Bad Request — invalid JSON body, missing required fields, or invalid parameters.",
    "content": {
        "application/json": {
            "example": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid request payload or parameters.",
                    "details": [
                        {
                            "field": "rating",
                            "issue": "Input should be less than or equal to 10",
                        }
                    ],
                }
            }
        }
    },
}

INVALID_QUERY_BAD_REQUEST_RESPONSE = {
    "model": ErrorResponse,
    "description": "Bad Request — invalid query filter value (e.g., unsupported enum or out-of-range rating).",
    "content": {
        "application/json": {
            "example": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid request payload or parameters.",
                    "details": [
                        {
                            "field": "min_rating",
                            "issue": "Input should be less than or equal to 10",
                        }
                    ],
                }
            }
        }
    },
}

INVALID_ID_BAD_REQUEST_RESPONSE = {
    "model": ErrorResponse,
    "description": "Bad Request — `media_id` must be a positive integer (>= 1).",
    "content": {
        "application/json": {
            "example": {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Invalid request payload or parameters.",
                    "details": [
                        {
                            "field": "media_id",
                            "issue": "Input should be greater than or equal to 1",
                        }
                    ],
                }
            }
        }
    },
}

NOT_FOUND_RESPONSE = {
    "model": ErrorResponse,
    "description": "Not Found — no media item exists with the specified ID.",
    "content": {
        "application/json": {
            "example": {
                "error": {
                    "code": "NOT_FOUND",
                    "message": "Media item with id 999 was not found.",
                }
            }
        }
    },
}

router = APIRouter(prefix="/api/v1")


@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Health check",
    description="Verify that the Personal Media Library API server is running and responsive.",
)
def health_check() -> HealthResponse:
    """Return service health metadata."""
    return HealthResponse(
        status="ok",
        service="Personal Media Library API",
        version="1.0.0",
    )


@router.post(
    "/media",
    response_model=MediaResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Media"],
    summary="Create a new media item",
    description=(
        "Add a new movie, book, or game to your personal library. "
        "Required fields are `title`, `media_type`, and `creator`."
    ),
    responses={400: BAD_REQUEST_RESPONSE},
)
def create_media_item(
    payload: MediaCreate,
    db: sqlite3.Connection = Depends(get_db),
) -> MediaResponse:
    """Create and persist a new media item."""
    created = repository.create_media(db, payload)
    return MediaResponse(**created)


@router.get(
    "/media",
    response_model=MediaListResponse,
    status_code=status.HTTP_200_OK,
    tags=["Media"],
    summary="List all media items",
    description=(
        "Retrieve all media items in your personal library. "
        "Optionally filter by `media_type`, `status`, `genre`, `min_rating`, or keyword `search`."
    ),
    responses={400: INVALID_QUERY_BAD_REQUEST_RESPONSE},
)
def list_media_items(
    media_type: Optional[MediaType] = Query(
        default=None,
        description="Filter by media category (`movie`, `book`, or `game`).",
    ),
    media_status: Optional[MediaStatus] = Query(
        default=None,
        alias="status",
        description="Filter by progress status (`planned`, `in_progress`, `completed`, or `dropped`).",
    ),
    genre: Optional[str] = Query(
        default=None,
        description="Filter by exact genre name (case-insensitive).",
    ),
    min_rating: Optional[int] = Query(
        default=None,
        ge=1,
        le=10,
        description="Filter items with a rating greater than or equal to this value (1–10).",
    ),
    search: Optional[str] = Query(
        default=None,
        description="Case-insensitive keyword search across title, creator, and notes.",
    ),
    db: sqlite3.Connection = Depends(get_db),
) -> MediaListResponse:
    """Return all media items matching the provided query filters."""
    records = repository.list_media(
        db,
        media_type=media_type,
        status=media_status,
        genre=genre,
        min_rating=min_rating,
        search=search,
    )
    items = [MediaResponse(**record) for record in records]
    return MediaListResponse(total=len(items), items=items)


@router.get(
    "/media/{media_id}",
    response_model=MediaResponse,
    status_code=status.HTTP_200_OK,
    tags=["Media"],
    summary="Get a single media item by ID",
    description="Fetch full details for one movie, book, or game using its numeric `media_id`.",
    responses={400: INVALID_ID_BAD_REQUEST_RESPONSE, 404: NOT_FOUND_RESPONSE},
)
def get_media_item(
    media_id: int = Path(..., ge=1, description="Positive integer ID of the media item."),
    db: sqlite3.Connection = Depends(get_db),
) -> MediaResponse:
    """Retrieve a single media item or raise 404 if it does not exist."""
    record = repository.get_media_by_id(db, media_id)
    if record is None:
        raise NotFoundError(f"Media item with id {media_id} was not found.")
    return MediaResponse(**record)


@router.put(
    "/media/{media_id}",
    response_model=MediaResponse,
    status_code=status.HTTP_200_OK,
    tags=["Media"],
    summary="Replace an existing media item",
    description=(
        "Perform a full update of an existing media item. All required fields (`title`, "
        "`media_type`, `creator`) must be provided; omitted optional fields reset to defaults."
    ),
    responses={400: BAD_REQUEST_RESPONSE, 404: NOT_FOUND_RESPONSE},
)
def update_media_item(
    payload: MediaUpdate,
    media_id: int = Path(..., ge=1, description="Positive integer ID of the media item."),
    db: sqlite3.Connection = Depends(get_db),
) -> MediaResponse:
    """Replace all mutable fields on an existing media item."""
    updated = repository.replace_media(db, media_id, payload)
    if updated is None:
        raise NotFoundError(f"Media item with id {media_id} was not found.")
    return MediaResponse(**updated)


@router.patch(
    "/media/{media_id}",
    response_model=MediaResponse,
    status_code=status.HTTP_200_OK,
    tags=["Media"],
    summary="Partially update a media item",
    description=(
        "Update one or more fields (such as `status`, `rating`, or `notes`) without resending "
        "the entire resource. Rejects empty payloads and null values on required fields."
    ),
    responses={400: BAD_REQUEST_RESPONSE, 404: NOT_FOUND_RESPONSE},
)
def patch_media_item(
    payload: MediaPatch,
    media_id: int = Path(..., ge=1, description="Positive integer ID of the media item."),
    db: sqlite3.Connection = Depends(get_db),
) -> MediaResponse:
    """Apply a partial update to an existing media item."""
    provided = payload.model_dump(exclude_unset=True)
    if not provided:
        raise BadRequestError("At least one field must be provided for a partial update.")

    # Guard against explicitly setting non-nullable fields to null via PATCH
    for required_field in ("title", "media_type", "creator", "status"):
        if required_field in provided and provided[required_field] is None:
            raise BadRequestError(f"Field '{required_field}' cannot be null.")

    updated = repository.patch_media(db, media_id, payload)
    if updated is None:
        raise NotFoundError(f"Media item with id {media_id} was not found.")
    return MediaResponse(**updated)


@router.delete(
    "/media/{media_id}",
    response_model=DeleteResponse,
    status_code=status.HTTP_200_OK,
    tags=["Media"],
    summary="Delete a media item",
    description="Permanently remove a media item from your personal library by its `media_id`.",
    responses={400: INVALID_ID_BAD_REQUEST_RESPONSE, 404: NOT_FOUND_RESPONSE},
)
def delete_media_item(
    media_id: int = Path(..., ge=1, description="Positive integer ID of the media item."),
    db: sqlite3.Connection = Depends(get_db),
) -> DeleteResponse:
    """Delete a media item or raise 404 if the ID does not exist."""
    deleted = repository.delete_media(db, media_id)
    if not deleted:
        raise NotFoundError(f"Media item with id {media_id} was not found.")
    return DeleteResponse(
        message="Media item deleted successfully.",
        deleted_id=media_id,
    )
