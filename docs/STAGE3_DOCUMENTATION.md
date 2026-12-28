# Stage 3: Professional Documentation — Personal Media Library API

This document consolidates both required Stage 3 documentation deliverables for the **Personal Media Library API**:

1. **Part 1: Public / Technical Reference (The API Contract)** — how to call every endpoint, expected request payloads, response shapes, error contracts, and OpenAPI/Swagger specs.
2. **Part 2: The User Guide (The Project Summary)** — why the API exists, how it is architected, how to clone and run it locally, and why key REST design decisions were made.

> **Companion Files in This Repository:**  
> - Interactive Swagger UI (when running locally): `http://127.0.0.1:8000/docs`  
> - Interactive ReDoc (when running locally): `http://127.0.0.1:8000/redoc`  
> - Exported OpenAPI 3.1 Specs: [`docs/openapi.json`](openapi.json) | [`docs/openapi.yaml`](openapi.yaml)  
> - Standalone API Reference: [`docs/API_REFERENCE.md`](API_REFERENCE.md) | Standalone User Guide: [`README.md`](../README.md)

---

## Part 1: The Public / Technical Reference (The API Contract)

### Standard: OpenAPI 3.1 / Swagger

FastAPI automatically generates the live OpenAPI 3.1 specification at `/openapi.json` and renders interactive Swagger UI at `/docs` directly from the Pydantic schemas (`app/schemas.py`) and route definitions (`app/routes.py`). Offline exports are committed at [`docs/openapi.json`](openapi.json) and [`docs/openapi.yaml`](openapi.yaml) via `scripts/export_openapi.py`.

![Swagger UI Overview](screenshots/swagger_overview.png)

### 1.1 Endpoint Overview & Allowed HTTP Methods

**Base URL (local):** `http://127.0.0.1:8000`  
**Content-Type:** `application/json`

| HTTP Method | Endpoint | Purpose | Success Status | Error Statuses |
| :--- | :--- | :--- | :---: | :--- |
| `GET` | `/` | Root metadata and quick links to docs/endpoints | `200 OK` | — |
| `GET` | `/api/v1/health` | Service liveness health check | `200 OK` | — |
| `POST` | `/api/v1/media` | Create a new movie, book, or game | `201 Created` | `400 Bad Request` |
| `GET` | `/api/v1/media` | List all media items (with optional filters) | `200 OK` | `400 Bad Request` |
| `GET` | `/api/v1/media/{media_id}` | Fetch a single media item by ID | `200 OK` | `400`, `404` |
| `PUT` | `/api/v1/media/{media_id}` | Fully replace an existing media item | `200 OK` | `400`, `404` |
| `PATCH` | `/api/v1/media/{media_id}` | Partially update specific fields on an item | `200 OK` | `400`, `404` |
| `DELETE` | `/api/v1/media/{media_id}` | Permanently delete a media item by ID | `200 OK` | `400`, `404` |

---

### 1.2 Request Structure

#### `POST /api/v1/media` (Create) & `PUT /api/v1/media/{media_id}` (Full Replace)

- **Required fields:** `title` (`1–200` chars, non-blank), `media_type` (`"movie" | "book" | "game"`), `creator` (`1–150` chars, non-blank)
- **Optional fields:** `release_year` (`1000–2100`), `genre` (max `100` chars), `status` (`"planned"` default, `"in_progress"`, `"completed"`, `"dropped"`), `rating` (`1–10` or `null`), `notes` (max `1000` chars)
- Unknown fields are rejected (`extra="forbid"`).

```json
{
  "title": "Dune",
  "media_type": "book",
  "creator": "Frank Herbert",
  "release_year": 1965,
  "genre": "Science Fiction",
  "status": "completed",
  "rating": 9,
  "notes": "Masterpiece world-building and politics."
}
```

#### `PATCH /api/v1/media/{media_id}` (Partial Update)

- **Path parameter:** `media_id` (`integer >= 1`)
- **Request body:** Any subset of mutable fields. Empty JSON `{}` or setting required fields (`title`, `media_type`, `creator`, `status`) to `null` returns `400 Bad Request`.

```json
{
  "status": "completed",
  "rating": 10
}
```

#### `GET /api/v1/media` (List & Filter Query Parameters)

| Query Parameter | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `media_type` | enum | `?media_type=movie` | Filter by `movie`, `book`, or `game` |
| `status` | enum | `?status=completed` | Filter by `planned`, `in_progress`, `completed`, or `dropped` |
| `genre` | string | `?genre=Science%20Fiction` | Case-insensitive exact genre match |
| `min_rating` | integer (`1–10`) | `?min_rating=8` | Return items with `rating >= min_rating` |
| `search` | string | `?search=Nolan` | Case-insensitive search across `title`, `creator`, and `notes` |

#### `GET /api/v1/media/{media_id}` & `DELETE /api/v1/media/{media_id}`

- **Path parameter:** `media_id` (positive integer `>= 1`; `0` or negative values return `400 Bad Request`).

---

### 1.3 Response Structure

#### `POST /api/v1/media` (`201 Created`) and `GET / PUT / PATCH` Single Item (`200 OK`)

```json
{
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
  "updated_at": "2026-12-28T06:00:00Z"
}
```

#### `GET /api/v1/media` (`200 OK`)

Returns a `total` count and an `items` array of media objects:

```json
{
  "total": 5,
  "items": [
    {
      "id": 5,
      "title": "Spirited Away",
      "media_type": "movie",
      "creator": "Hayao Miyazaki",
      "release_year": 2001,
      "genre": "Animation",
      "status": "completed",
      "rating": 10,
      "notes": "Timeless Studio Ghibli masterpiece.",
      "created_at": "2026-12-28T06:11:19Z",
      "updated_at": "2026-12-28T06:11:19Z"
    }
  ]
}
```

Live execution in Swagger UI (`GET /api/v1/media` returning HTTP `200`):

![Swagger UI Live GET Response](screenshots/swagger_get_media.png)

#### `DELETE /api/v1/media/{media_id}` (`200 OK`)

```json
{
  "message": "Media item deleted successfully.",
  "deleted_id": 1
}
```

---

### 1.4 Live CRUD Verification Screenshots (Swagger UI)

All CRUD endpoints and post-delete `404` error handling were executed live in Swagger UI (`/docs`):

**Create (`POST /api/v1/media` → `201 Created`):**
![Create Media Item — 201 Created](screenshots/swagger_post_create.png)

**Read One (`GET /api/v1/media/7` → `200 OK`):**
![Get Media Item by ID — 200 OK](screenshots/swagger_get_by_id.png)

**Full Update (`PUT /api/v1/media/7` → `200 OK`):**
![Replace Media Item with PUT — 200 OK](screenshots/swagger_put_replace.png)

**Partial Update (`PATCH /api/v1/media/7` → `200 OK`):**
![Partial Update Media Item with PATCH — 200 OK](screenshots/swagger_patch_update.png)

**Delete (`DELETE /api/v1/media/7` → `200 OK`):**
![Delete Media Item — 200 OK](screenshots/swagger_delete_media.png)

**Post-Delete Verification (`GET /api/v1/media/7` → `404 Not Found`):**
![Verify Deleted Item Returns 404 Not Found](screenshots/swagger_error_404.png)

---

### 1.5 Error Handling

All `4xx` responses use a single standardized JSON envelope under `"error"` (`app/main.py`):

#### `400 Bad Request` — Validation Error (`VALIDATION_ERROR`)
Returned when required fields are missing, strings are blank, numeric ranges are exceeded (e.g., `rating: 15`), unknown fields are sent, or path/query parameters are invalid.

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request payload or parameters.",
    "details": [
      {
        "field": "rating",
        "issue": "Input should be less than or equal to 10"
      }
    ]
  }
}
```

#### `400 Bad Request` — Business Rule Error (`BAD_REQUEST`)
Returned when a `PATCH` body is empty (`{}`) or sets a non-nullable required field to `null`.

```json
{
  "error": {
    "code": "BAD_REQUEST",
    "message": "At least one field must be provided for a partial update."
  }
}
```

#### `404 Not Found` (`NOT_FOUND`)
Returned when `media_id` does not exist in SQLite or an unknown route is requested.

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Media item with id 999 was not found."
  }
}
```

---

## Part 2: The User Guide (The Project Summary)

### 2.1 Project Overview

People often track movies to watch, books to read, and games to play across disconnected apps, sticky notes, and spreadsheets. **Personal Media Library API** solves that fragmentation by providing one unified RESTful backend where users and client applications can store, filter, search, rate (`1–10`), track progress (`planned`, `in_progress`, `completed`, `dropped`), update, and delete movies, books, and games through a consistent JSON contract backed by SQLite.

---

### 2.2 Architecture Diagram

```mermaid
flowchart LR
    Client["Client (Swagger UI / Postman / Web or Mobile App)"]
    API["FastAPI Server (app/routes.py + app/schemas.py)"]
    Repo["Repository Layer (app/repository.py)"]
    DB[("SQLite Database (data/media_library.db)")]

    Client -->|"HTTP JSON Request (GET, POST, PUT, PATCH, DELETE)"| API
    API -->|"Validated Pydantic Data"| Repo
    Repo -->|"Parameterized SQL Queries"| DB
    DB -->|"Rows"| Repo
    Repo -->|"Dict Records"| API
    API -->|"Serialized JSON + Status Code (200/201/400/404)"| Client
```

---

### 2.3 Setup Instructions (Clone & Run Locally)

**Prerequisites:** Python 3.10+

**Windows (PowerShell):**
```powershell
git clone https://github.com/angkool150/personal-media-library-api.git
cd personal-media-library-api
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/seed_db.py
uvicorn app.main:app --reload
```

**macOS / Linux:**
```bash
git clone https://github.com/angkool150/personal-media-library-api.git
cd personal-media-library-api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/seed_db.py
uvicorn app.main:app --reload
```

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`
- **Run Unit Tests (9/9 passing on an isolated temporary DB):**
  ```bash
  pytest -v
  ```

---

### 2.4 API Design Choices

1. **URI Versioning (`/api/v1/media`):** Prefixing all routes with `/api/v1` allows future schema changes (`/api/v2/media`) without breaking existing clients.
2. **Plural Resource Nouns Without Action Verbs:** URLs name resources (`/media`, `/media/{media_id}`) while HTTP methods (`POST`, `GET`, `PUT`, `PATCH`, `DELETE`) express the action—avoiding RPC-style URLs like `/deleteMedia`.
3. **Explicit Status Code Contract (`200`, `201`, `400`, `404`):** `POST` returns `201 Created`; reads/updates/deletes return `200 OK`; validation failures return `400 Bad Request` (replacing FastAPI's default `422`); missing records return `404 Not Found`.
4. **Uniform JSON Error Envelope:** Every error returns `{ "error": { "code", "message", "details" } }` so clients need only one error parser.
5. **Strict Input Validation & Parameterized SQL:** Pydantic enforces enums, length/range constraints, and `extra="forbid"`; `app/repository.py` uses parameterized `?` SQLite queries exclusively to prevent SQL injection.
6. **Layered Separation of Concerns & Zero-Config SQLite:** Splitting `routes.py`, `schemas.py`, `repository.py`, and `database.py` keeps each module focused and easy to extend, while SQLite lets any developer clone and run the project immediately with no external database daemon.

---

## Final Submission Checklist

- [x] **Working codebase that runs locally** (`uvicorn app.main:app --reload`, verified on `http://127.0.0.1:8000`)
- [x] **Full CRUD on primary resource** (`POST`, `GET` list/filter, `GET` by ID, `PUT`, `PATCH`, `DELETE` on `/api/v1/media`)
- [x] **3 to 5+ passing unit tests** (9/9 passing Pytest tests in `tests/test_media_api.py`)
- [x] **OpenAPI / Swagger specification** (live `/docs`, `/redoc`, `/openapi.json`, plus `docs/openapi.json`, `docs/openapi.yaml`, and `docs/API_REFERENCE.md`)
- [x] **User Guide** (`README.md` + Part 2 above with overview, architecture diagram, clone/setup instructions, and REST design choices)
- [x] **Clean, commented code with clear directory structure** (`app/`, `docs/`, `scripts/`, `tests/`)
