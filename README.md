# Personal Media Library API

A clean, fully documented RESTful API built with **Python (FastAPI)** and **SQLite** for managing a personal collection of **movies**, **books**, and **games**.

> **Quick Links:**  
> - **Interactive Docs (local):** Swagger UI `http://127.0.0.1:8000/docs` | ReDoc `http://127.0.0.1:8000/redoc`  
> - **OpenAPI 3.1 Specs:** [`docs/openapi.json`](docs/openapi.json) | [`docs/openapi.yaml`](docs/openapi.yaml)  
> - **Companion Docs:** [`docs/STAGE1_SCOPING.md`](docs/STAGE1_SCOPING.md) | [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md) | [`docs/STAGE3_DOCUMENTATION.md`](docs/STAGE3_DOCUMENTATION.md) | [Word Version (`.docx`)](docs/Stage3_Professional_Documentation.docx)

## Table of Contents

- [Stage 1: Ideation & Scoping](#stage-1-ideation--scoping)
- [Stage 2: Technical Implementation (The Build)](#stage-2-technical-implementation-the-build)
- [Stage 3: Professional Documentation](#stage-3-professional-documentation)
  - [Part 1: Public / Technical Reference (The API Contract)](#part-1-public--technical-reference-the-api-contract)
  - [Part 2: The User Guide (Project Summary & API Design Choices)](#part-2-the-user-guide-project-summary--api-design-choices)
- [Final Submission Checklist](#final-submission-checklist)

---

## Stage 1: Ideation & Scoping

### 1.1 Chosen API Idea & Problem Description

**Project Title:** Personal Media Library API (Movie / Book / Game Tracker)

People often track the movies they want to watch, books they are reading, and games they are playing across disconnected apps, sticky notes, and spreadsheets. Because each medium lives in a different silo, it is difficult to maintain a single backlog, record progress statuses, rate finished titles, or search personal reviews in one place. **Personal Media Library API** solves that fragmentation by providing one unified RESTful backend where users and client apps can:

- **Create** entries for movies, books, and games with creator metadata, release year, genre, progress status, personal ratings (`1`–`10`), and notes.
- **Read & Filter** the entire collection or look up a specific entry by ID, filtering by category (`movie`, `book`, `game`), status (`planned`, `in_progress`, `completed`, `dropped`), genre, minimum rating, or keyword search.
- **Update** entries either completely (`PUT`) or partially (`PATCH`, e.g., updating only a rating or status).
- **Delete** entries cleanly with consistent JSON confirmations and error handling.

### 1.2 Primary Resource

- **Resource Name:** `media` (versioned plural collection URI: `/api/v1/media`)
- **Database Table:** `media_items` (SQLite: `data/media_library.db`)

### 1.3 Resource Field Specification

| Field | Type | Required | Constraints / Allowed Values | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `integer` | Auto | Auto-increment primary key (`>= 1`) | Unique identifier assigned by the database |
| `title` | `string` | Yes | `1`–`200` chars, non-blank | Name of the movie, book, or game |
| `media_type` | `string` (enum) | Yes | `movie`, `book`, `game` | Category of the media item |
| `creator` | `string` | Yes | `1`–`150` chars, non-blank | Author (book), director (movie), or studio (game) |
| `release_year` | `integer \| null` | No | `1000`–`2100` | Four-digit publication or release year |
| `genre` | `string \| null` | No | Max `100` chars | Primary genre label (e.g., `Science Fiction`) |
| `status` | `string` (enum) | No | `planned` (default), `in_progress`, `completed`, `dropped` | Personal progress status |
| `rating` | `integer \| null` | No | `1`–`10` | Personal rating score, or `null` if unrated |
| `notes` | `string \| null` | No | Max `1000` chars | Personal thoughts, bookmark, or mini-review |
| `created_at` | `string` | Auto | ISO-8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) | Timestamp when the record was created |
| `updated_at` | `string` | Auto | ISO-8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) | Timestamp when the record was last updated |

### 1.4 Chosen Tech Stack

- **Backend Framework:** Python 3.10+ & **FastAPI** (auto-generates interactive OpenAPI 3.1 / Swagger docs and enforces Pydantic validation)
- **Database:** **SQLite** (zero external server setup; auto-created at `data/media_library.db`)
- **Testing:** **Pytest** + FastAPI `TestClient` (`httpx`)
- **Documentation Tooling:** Live **Swagger UI** (`/docs`), **ReDoc** (`/redoc`), exported [`docs/openapi.json`](docs/openapi.json) & [`docs/openapi.yaml`](docs/openapi.yaml)

---

## Stage 2: Technical Implementation (The Build)

### 2.1 Architecture Diagram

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

Plain-text overview:

```text
+-----------------------------------+      HTTP / JSON      +----------------------------------+      SQLite SQL      +-------------------------------+
|              Client               | --------------------> |            API Server            | -------------------> |           Database            |
| Swagger UI, Postman, curl, Frontend| <-------------------- | FastAPI + Pydantic + Repository  | <------------------- | SQLite (data/media_library.db)|
+-----------------------------------+  200 / 201 / 400 / 404 +----------------------------------+        Rows          +-------------------------------+
```

### 2.2 Directory Structure

```text
personal-media-library-api/
├── app/
│   ├── __init__.py                            # Package marker
│   ├── main.py                                # FastAPI app setup, startup DB init, 400/404 handlers, OpenAPI config
│   ├── database.py                            # SQLite connection lifecycle & media_items table creation
│   ├── schemas.py                             # Pydantic request, response, enum, and error models
│   ├── repository.py                          # Parameterized SQLite CRUD query functions
│   └── routes.py                              # Versioned REST endpoints under /api/v1
├── docs/
│   ├── STAGE1_SCOPING.md                      # Stage 1 ideation, problem scope, fields, and endpoint checklist
│   ├── STAGE3_DOCUMENTATION.md                # Combined Stage 3 Technical Reference, User Guide, and Swagger screenshots
│   ├── Stage3_Professional_Documentation.docx # Word (.docx) Stage 3 Professional Documentation with screenshots
│   ├── API_REFERENCE.md                       # Human-readable endpoint, payload, and error contract reference
│   ├── openapi.json                           # Exported OpenAPI 3.1 specification (JSON)
│   ├── openapi.yaml                           # Exported OpenAPI 3.1 specification (YAML)
│   └── screenshots/                           # Swagger UI screenshots embedded in documentation
├── scripts/
│   ├── export_openapi.py                      # Regenerates docs/openapi.json and docs/openapi.yaml from app code
│   └── seed_db.py                             # Populates 5 sample movies, books, and games into SQLite
├── tests/
│   ├── __init__.py
│   └── test_media_api.py                      # Automated Pytest unit test suite (9 tests, isolated temp DB)
├── requirements.txt                           # Python dependencies
├── .gitignore                                 # Ignores virtual environments, caches, IDE runtime, and local DB files
└── README.md                                  # Complete Project Documentation (Stages 1–3, this file)
```

### 2.3 Setup & Running Locally

#### Prerequisites

- **Python 3.10+** (`py --version` on Windows or `python3 --version` on macOS/Linux)

#### Step 1: Clone the Repository & Create a Virtual Environment

**Windows (PowerShell):**
```powershell
git clone https://github.com/angkool150/personal-media-library-api.git
cd personal-media-library-api
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
git clone https://github.com/angkool150/personal-media-library-api.git
cd personal-media-library-api
python3 -m venv .venv
source .venv/bin/activate
```

#### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 3 (Optional): Seed Sample Movies, Books & Games

```bash
python scripts/seed_db.py
```

#### Step 4: Start the API Server

```bash
uvicorn app.main:app --reload
```

The server starts at **`http://127.0.0.1:8000`**. The SQLite database (`data/media_library.db`) is created automatically on startup.

#### Step 5: Run the Automated Unit Test Suite

```bash
pytest -v
```

*(Runs **9 automated unit tests** in `tests/test_media_api.py` covering health check, `POST` 201 creation, `400` validation errors, `GET` list/filtering/search, `GET` by ID + `404`, `PUT` full replace, `PATCH` partial update + empty-payload `400`, `DELETE` `200` then `404`, and OpenAPI `400`/`404` spec verification. Tests use an isolated temporary SQLite database in pytest's `tmp_path` so your real `data/media_library.db` is never modified.)*

---

## Stage 3: Professional Documentation

### Part 1: Public / Technical Reference (The API Contract)

**Standard:** OpenAPI 3.1 (Swagger). Start the server and open **`http://127.0.0.1:8000/docs`** (Swagger UI) or **`http://127.0.0.1:8000/redoc`** (ReDoc), or inspect the offline exports at [`docs/openapi.json`](docs/openapi.json) and [`docs/openapi.yaml`](docs/openapi.yaml).

![Swagger UI Overview](docs/screenshots/swagger_overview.png)

#### 3.1.1 Endpoint Overview & Allowed HTTP Methods

**Base URL (local):** `http://127.0.0.1:8000`  
**Content-Type:** `application/json`

| Method | Endpoint | Purpose | Success Status | Error Statuses |
| :--- | :--- | :--- | :---: | :--- |
| `GET` | `/` | Root metadata and links to docs/endpoints | `200 OK` | — |
| `GET` | `/api/v1/health` | Verify API server availability | `200 OK` | — |
| `POST` | `/api/v1/media` | Create a new movie, book, or game | `201 Created` | `400 Bad Request` |
| `GET` | `/api/v1/media` | List all media items (with optional filters) | `200 OK` | `400 Bad Request` |
| `GET` | `/api/v1/media/{media_id}` | Fetch a single media item by ID | `200 OK` | `400`, `404` |
| `PUT` | `/api/v1/media/{media_id}` | Fully replace an existing media item | `200 OK` | `400`, `404` |
| `PATCH` | `/api/v1/media/{media_id}` | Partially update fields on an existing media item | `200 OK` | `400`, `404` |
| `DELETE` | `/api/v1/media/{media_id}` | Permanently delete a media item | `200 OK` | `400`, `404` |

#### 3.1.2 Request Structure

- **`POST /api/v1/media` & `PUT /api/v1/media/{media_id}`:** Requires `title`, `media_type` (`movie` | `book` | `game`), and `creator`. Optional fields: `release_year` (`1000`–`2100`), `genre`, `status` (default: `planned`), `rating` (`1`–`10`), `notes`. Unknown fields are rejected (`extra="forbid"`).
- **`PATCH /api/v1/media/{media_id}`:** Accepts any subset of mutable fields; empty `{}` or setting required fields to `null` returns `400 Bad Request`.
- **`GET /api/v1/media` Query Parameters:**

| Parameter | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `media_type` | enum | `?media_type=movie` | Filter by `movie`, `book`, or `game` |
| `status` | enum | `?status=completed` | Filter by `planned`, `in_progress`, `completed`, or `dropped` |
| `genre` | string | `?genre=Science%20Fiction` | Case-insensitive exact genre match |
| `min_rating` | integer (`1`–`10`) | `?min_rating=8` | Return items rated `>= min_rating` |
| `search` | string | `?search=Nolan` | Case-insensitive search across `title`, `creator`, and `notes` |

#### Quick `curl` Request Examples

```bash
# Create a media item (POST /api/v1/media)
curl -X POST http://127.0.0.1:8000/api/v1/media \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Dune",
    "media_type": "book",
    "creator": "Frank Herbert",
    "release_year": 1965,
    "genre": "Science Fiction",
    "status": "completed",
    "rating": 9,
    "notes": "Masterpiece world-building."
  }'

# List & filter media items (GET /api/v1/media)
curl "http://127.0.0.1:8000/api/v1/media?media_type=book&min_rating=8"

# Get a single item (GET /api/v1/media/1)
curl http://127.0.0.1:8000/api/v1/media/1

# Replace an item (PUT /api/v1/media/1)
curl -X PUT http://127.0.0.1:8000/api/v1/media/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Dune: Part One",
    "media_type": "movie",
    "creator": "Denis Villeneuve",
    "release_year": 2021,
    "genre": "Science Fiction",
    "status": "completed",
    "rating": 10,
    "notes": "Incredible visuals and soundtrack."
  }'

# Partially update an item (PATCH /api/v1/media/1)
curl -X PATCH http://127.0.0.1:8000/api/v1/media/1 \
  -H "Content-Type: application/json" \
  -d '{"status": "completed", "rating": 10}'

# Delete an item (DELETE /api/v1/media/1)
curl -X DELETE http://127.0.0.1:8000/api/v1/media/1
```

#### 3.1.3 Response Structure

**Single Item — `POST` (`201 Created`) & `GET / PUT / PATCH` (`200 OK`):**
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

**Collection — `GET /api/v1/media` (`200 OK`):** Returns `{ "total": <int>, "items": [ ... ] }`.

![Swagger UI Live GET Response](docs/screenshots/swagger_get_media.png)

**Delete Confirmation — `DELETE /api/v1/media/{media_id}` (`200 OK`):**
```json
{
  "message": "Media item deleted successfully.",
  "deleted_id": 1
}
```

#### 3.1.4 Live CRUD Verification Screenshots (Swagger UI)

Every CRUD operation and post-delete `404` check was executed live against SQLite in Swagger UI (`/docs`):

**1. Create (`POST /api/v1/media` → `201 Created`):**
![Create Media Item — 201 Created](docs/screenshots/swagger_post_create.png)

**2. Read One (`GET /api/v1/media/7` → `200 OK`):**
![Get Media Item by ID — 200 OK](docs/screenshots/swagger_get_by_id.png)

**3. Full Update (`PUT /api/v1/media/7` → `200 OK`):**
![Replace Media Item with PUT — 200 OK](docs/screenshots/swagger_put_replace.png)

**4. Partial Update (`PATCH /api/v1/media/7` → `200 OK`):**
![Partial Update Media Item with PATCH — 200 OK](docs/screenshots/swagger_patch_update.png)

**5. Delete (`DELETE /api/v1/media/7` → `200 OK`):**
![Delete Media Item — 200 OK](docs/screenshots/swagger_delete_media.png)

**6. Post-Delete Verification (`GET /api/v1/media/7` → `404 Not Found`):**
![Verify Deleted Item Returns 404 Not Found](docs/screenshots/swagger_error_404.png)

#### 3.1.5 Error Handling Contract

Every error returns a consistent JSON envelope under `"error"`:

**`400 Bad Request` — Validation Error (`VALIDATION_ERROR`):**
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

**`400 Bad Request` — Business Rule Error (`BAD_REQUEST`):**
```json
{
  "error": {
    "code": "BAD_REQUEST",
    "message": "At least one field must be provided for a partial update."
  }
}
```

**`404 Not Found` (`NOT_FOUND`):**
```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Media item with id 999 was not found."
  }
}
```

---

### Part 2: The User Guide (Project Summary & API Design Choices)

*(See [Stage 1.1](#11-chosen-api-idea--problem-description) for the Project Overview, [Stage 2.1](#21-architecture-diagram) for the Architecture Diagram, and [Stage 2.3](#23-setup--running-locally) for Clone & Local Setup Instructions.)*

#### API Design Choices

1. **URI Versioning (`/api/v1/media`):** Prefixing all routes with `/api/v1` allows future breaking schema changes (e.g., `/api/v2/media`) without breaking existing clients.
2. **Resource-Oriented Plural URLs (No Verbs):** Endpoints identify nouns (`/media`, `/media/{media_id}`) while HTTP methods express the action (`POST` to create, `GET` to read, `PUT` to replace, `PATCH` to partially update, `DELETE` to remove). Action-style URLs like `/deleteMedia` or `?action=delete` are intentionally avoided.
3. **Clear HTTP Status Code Contract (`200`, `201`, `400`, `404`):**
   - `201 Created` is returned whenever `POST /api/v1/media` inserts a new resource.
   - `200 OK` is returned for successful reads, updates, and deletions (with JSON confirmation).
   - `400 Bad Request` is returned for all input validation failures (via a custom `RequestValidationError` handler that replaces FastAPI's default `422` with a clearer, standardized `400` payload).
   - `404 Not Found` is returned whenever a requested `media_id` does not exist.
4. **Consistent JSON Error Envelope:** Every error returns `{ "error": { "code": "...", "message": "...", "details": [...] } }` so client developers only need one error parser across the entire API.
5. **Strict Input Validation & SQL Safety:** Pydantic validates enums (`media_type`, `status`), numeric ranges (`rating` `1`–`10`, `release_year` `1000`–`2100`), rejects blank strings and typos (`extra="forbid"`), and the repository layer uses parameterized SQL queries (`?` placeholders) exclusively to prevent SQL injection.
6. **Layered Separation of Concerns:** Splitting routing (`routes.py`), validation (`schemas.py`), persistence (`repository.py`), and database setup (`database.py`) keeps every file small, commented, and easy for a new developer to extend (for example, swapping SQLite for PostgreSQL only requires updating `database.py` and `repository.py`).
7. **Zero-Config Local Persistence with SQLite:** Using SQLite requires no separate database daemon, meaning any developer or grader can clone the project and run both the server and unit tests in under a minute.

---

## Final Submission Checklist

- [x] **Working codebase that runs locally** (`uvicorn app.main:app --reload` at `http://127.0.0.1:8000`)
- [x] **Full CRUD on primary resource** (`POST`, `GET` list/filter, `GET` by ID, `PUT`, `PATCH`, `DELETE` on `/api/v1/media`)
- [x] **3 to 5+ passing unit tests** (**9/9 passing** Pytest unit tests in [`tests/test_media_api.py`](tests/test_media_api.py))
- [x] **OpenAPI / Swagger specification** (live `/docs` & `/redoc` + [`docs/openapi.json`](docs/openapi.json), [`docs/openapi.yaml`](docs/openapi.yaml), and [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md))
- [x] **User Guide** (Overview, Architecture Diagram, Clone/Setup Instructions, and REST API Design Choices in this `README.md` + [`docs/Stage3_Professional_Documentation.docx`](docs/Stage3_Professional_Documentation.docx))
- [x] **Clean, commented code with clear directory structure** (`app/`, `docs/`, `scripts/`, `tests/`)
