"""Pydantic request, response, and error schemas for the Personal Media Library API."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MediaType(str, Enum):
    """Supported categories of media stored in the personal library."""

    MOVIE = "movie"
    BOOK = "book"
    GAME = "game"


class MediaStatus(str, Enum):
    """Progress tracking states for a media item."""

    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    DROPPED = "dropped"


def _strip_required_text(value: str) -> str:
    """Trim whitespace and reject blank strings on required text fields."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Field cannot be empty or contain only whitespace.")
    return cleaned


def _strip_optional_text(value: Optional[str]) -> Optional[str]:
    """Trim whitespace on optional text fields and normalize empty strings to None."""
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned if cleaned else None


class MediaBase(BaseModel):
    """Shared fields and validation rules for creating and replacing media items."""

    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        ...,
        min_length=1,
        max_length=200,
        description="Title of the movie, book, or game.",
        examples=["Dune"],
    )
    media_type: MediaType = Field(
        ...,
        description="Category of the item: 'movie', 'book', or 'game'.",
        examples=["book"],
    )
    creator: str = Field(
        ...,
        min_length=1,
        max_length=150,
        description="Primary creator — author (book), director (movie), or studio (game).",
        examples=["Frank Herbert"],
    )
    release_year: Optional[int] = Field(
        default=None,
        ge=1000,
        le=2100,
        description="Four-digit publication or release year (1000–2100).",
        examples=[1965],
    )
    genre: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Primary genre or category label.",
        examples=["Science Fiction"],
    )
    status: MediaStatus = Field(
        default=MediaStatus.PLANNED,
        description="Current consumption status: 'planned', 'in_progress', 'completed', or 'dropped'.",
        examples=["completed"],
    )
    rating: Optional[int] = Field(
        default=None,
        ge=1,
        le=10,
        description="Personal score from 1 (lowest) to 10 (highest), or null if unrated.",
        examples=[9],
    )
    notes: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional personal review, thoughts, or bookmark notes.",
        examples=["Masterpiece world-building and politics."],
    )

    @field_validator("title", "creator")
    @classmethod
    def validate_required_strings(cls, value: str) -> str:
        return _strip_required_text(value)

    @field_validator("genre", "notes")
    @classmethod
    def validate_optional_strings(cls, value: Optional[str]) -> Optional[str]:
        return _strip_optional_text(value)


class MediaCreate(MediaBase):
    """Request payload for creating a new media item (POST /api/v1/media)."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "title": "Dune",
                "media_type": "book",
                "creator": "Frank Herbert",
                "release_year": 1965,
                "genre": "Science Fiction",
                "status": "completed",
                "rating": 9,
                "notes": "Masterpiece world-building and politics.",
            }
        },
    )


class MediaUpdate(MediaBase):
    """Request payload for fully replacing an existing media item (PUT /api/v1/media/{media_id})."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "title": "Dune: Part One",
                "media_type": "movie",
                "creator": "Denis Villeneuve",
                "release_year": 2021,
                "genre": "Science Fiction",
                "status": "completed",
                "rating": 10,
                "notes": "Stunning cinematography and score.",
            }
        },
    )


class MediaPatch(BaseModel):
    """Request payload for partially updating specific fields (PATCH /api/v1/media/{media_id})."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "status": "completed",
                "rating": 10,
                "notes": "Finished on a weekend — highly recommended.",
            }
        },
    )

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    media_type: Optional[MediaType] = Field(default=None)
    creator: Optional[str] = Field(default=None, min_length=1, max_length=150)
    release_year: Optional[int] = Field(default=None, ge=1000, le=2100)
    genre: Optional[str] = Field(default=None, max_length=100)
    status: Optional[MediaStatus] = Field(default=None)
    rating: Optional[int] = Field(default=None, ge=1, le=10)
    notes: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("title", "creator")
    @classmethod
    def validate_patch_required_strings(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return _strip_required_text(value)

    @field_validator("genre", "notes")
    @classmethod
    def validate_patch_optional_strings(cls, value: Optional[str]) -> Optional[str]:
        return _strip_optional_text(value)


class MediaResponse(MediaBase):
    """Representation of a persisted media item returned by the API."""

    id: int = Field(..., description="Unique numeric identifier assigned by the database.", examples=[1])
    created_at: str = Field(
        ...,
        description="UTC ISO-8601 timestamp when the item was created.",
        examples=["2026-12-28T06:00:00Z"],
    )
    updated_at: str = Field(
        ...,
        description="UTC ISO-8601 timestamp when the item was last modified.",
        examples=["2026-12-28T06:00:00Z"],
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "title": "Dune",
                "media_type": "book",
                "creator": "Frank Herbert",
                "release_year": 1965,
                "genre": "Science Fiction",
                "status": "completed",
                "rating": 9,
                "notes": "Masterpiece world-building and politics.",
                "created_at": "2026-12-28T06:00:00Z",
                "updated_at": "2026-12-28T06:00:00Z",
            }
        },
    )


class MediaListResponse(BaseModel):
    """Collection envelope returned when listing media items."""

    total: int = Field(..., description="Number of matching items returned.", examples=[2])
    items: list[MediaResponse] = Field(..., description="List of matching media items.")


class DeleteResponse(BaseModel):
    """Confirmation payload returned after deleting a media item."""

    message: str = Field(..., examples=["Media item deleted successfully."])
    deleted_id: int = Field(..., examples=[1])


class HealthResponse(BaseModel):
    """Service liveness payload returned by GET /api/v1/health."""

    status: str = Field(..., examples=["ok"])
    service: str = Field(..., examples=["Personal Media Library API"])
    version: str = Field(..., examples=["1.0.0"])


class ErrorDetail(BaseModel):
    """Field-level validation failure detail."""

    field: str = Field(..., description="Field or parameter location that failed validation.", examples=["rating"])
    issue: str = Field(..., description="Human-readable explanation of the validation error.", examples=["Input should be less than or equal to 10"])


class ErrorBody(BaseModel):
    """Structured error object returned for all 4xx and 5xx API responses."""

    code: str = Field(..., description="Machine-readable error code.", examples=["VALIDATION_ERROR"])
    message: str = Field(..., description="Summary describing what went wrong.", examples=["Invalid request payload or parameters."])
    details: Optional[list[ErrorDetail]] = Field(
        default=None,
        description="Optional list of field-specific validation issues.",
    )


class ErrorResponse(BaseModel):
    """Top-level error envelope returned consistently across all endpoints."""

    error: ErrorBody
