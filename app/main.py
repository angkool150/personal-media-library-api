"""Application entry point for the Personal Media Library REST API.

Configures the FastAPI instance, SQLite initialization lifecycle, consistent
JSON error handlers (mapping validation errors to HTTP 400), and clean OpenAPI
specification generation.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.database import init_db
from app.routes import BadRequestError, NotFoundError, router as api_v1_router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize the SQLite schema automatically when the server starts."""
    init_db()
    yield


app = FastAPI(
    title="Personal Media Library API",
    version="1.0.0",
    description=(
        "A RESTful API for managing a personal collection of **movies**, **books**, and **games**. "
        "Supports full CRUD operations, progress tracking, personal ratings (1–10), keyword search, "
        "and consistent JSON error handling backed by SQLite."
    ),
    openapi_tags=[
        {
            "name": "Media",
            "description": "Create, read, filter, update, and delete movies, books, and games.",
        },
        {
            "name": "System",
            "description": "Service metadata and health check endpoints.",
        },
    ],
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(_request: Request, exc: RequestValidationError) -> JSONResponse:
    """Return HTTP 400 Bad Request with clear field-level details for invalid input."""
    details = []
    for err in exc.errors():
        # Strip leading location prefixes ('body', 'query', 'path') for readability
        raw_loc = [str(part) for part in err.get("loc", ()) if part not in ("body", "query", "path")]
        field_name = ".".join(raw_loc) if raw_loc else "request"
        details.append({"field": field_name, "issue": err.get("msg", "Invalid value.")})

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid request payload or parameters.",
                "details": details,
            }
        },
    )


@app.exception_handler(BadRequestError)
async def handle_bad_request_error(_request: Request, exc: BadRequestError) -> JSONResponse:
    """Return HTTP 400 Bad Request for domain/business-rule input errors."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": {
                "code": "BAD_REQUEST",
                "message": exc.message,
            }
        },
    )


@app.exception_handler(NotFoundError)
async def handle_not_found_error(_request: Request, exc: NotFoundError) -> JSONResponse:
    """Return HTTP 404 Not Found when a requested media item does not exist."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": {
                "code": "NOT_FOUND",
                "message": exc.message,
            }
        },
    )


@app.exception_handler(StarletteHTTPException)
async def handle_http_exception(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Format framework-level HTTP errors (e.g., unknown route 404 or 405) consistently."""
    code_map = {
        400: "BAD_REQUEST",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
    }
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": code_map.get(exc.status_code, f"HTTP_{exc.status_code}"),
                "message": str(exc.detail),
            }
        },
    )


@app.get(
    "/",
    tags=["System"],
    summary="API landing metadata",
    description="Provides quick links to interactive Swagger documentation and the primary `/api/v1/media` endpoint.",
)
def read_root() -> dict[str, Any]:
    """Return helpful entry links when visiting the root URL in a browser."""
    return {
        "service": "Personal Media Library API",
        "version": "1.0.0",
        "docs_swagger": "/docs",
        "docs_redoc": "/redoc",
        "openapi_spec": "/openapi.json",
        "endpoints": {
            "health": "/api/v1/health",
            "media": "/api/v1/media",
        },
    }


# Register versioned REST routes under /api/v1
app.include_router(api_v1_router)


def custom_openapi() -> dict[str, Any]:
    """Generate OpenAPI schema that reflects our HTTP 400 validation handler instead of default 422."""
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        tags=app.openapi_tags,
        routes=app.routes,
    )

    # Remove FastAPI's auto-added 422 responses because RequestValidationError returns 400
    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            if isinstance(operation, dict) and "responses" in operation:
                operation["responses"].pop("422", None)

    # Remove unused default 422 validation schemas from components
    schemas_section = schema.get("components", {}).get("schemas", {})
    schemas_section.pop("HTTPValidationError", None)
    schemas_section.pop("ValidationError", None)

    app.openapi_schema = schema
    return app.openapi_schema


app.openapi = custom_openapi  # type: ignore[method-assign]
