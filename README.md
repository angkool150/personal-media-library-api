# Personal Media Library API

A clean, fully documented RESTful API built with **Python (FastAPI)** and **SQLite** for managing a personal collection of **movies**, **books**, and **games**.

---

## 1. Project Overview

People often track movies to watch, books to read, and games to play across disconnected apps, sticky notes, and spreadsheets. **Personal Media Library API** solves that fragmentation by providing one unified backend service where users and client apps can:

- **Create** entries for movies, books, and games with creator metadata, release year, genre, progress status, personal ratings (`1`–`10`), and notes.
- **Read & Filter** the entire collection or look up a specific entry by ID, filtering by category (`movie`, `book`, `game`), status (`planned`, `in_progress`, `completed`, `dropped`), genre, minimum rating, or keyword search.
- **Update** entries either completely (`PUT`) or partially (`PATCH`, e.g., updating only a rating or status).
- **Delete** entries cleanly with consistent JSON confirmations and error handling.

---

## 2. Architecture Diagram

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

---

## 3. Directory Structure

```text
personal-media-library-api/
├── app/
│   ├── __init__.py          # Package marker
│   ├── main.py              # FastAPI app setup, startup DB init, 400/404 handlers, OpenAPI config
│   ├── database.py          # SQLite connection lifecycle & media_items table creation
│   ├── schemas.py           # Pydantic request, response, enum, and error models
│   ├── repository.py        # Parameterized SQLite CRUD query functions
│   └── routes.py            # Versioned REST endpoints under /api/v1
├── docs/
│   ├── STAGE1_SCOPING.md                     # Stage 1 ideation, problem scope, fields, and endpoint checklist
│   ├── STAGE3_DOCUMENTATION.md               # Combined Stage 3 Technical Reference, User Guide, and Swagger screenshots
│   ├── Stage3_Professional_Documentation.docx # Word (.docx) Stage 3 Professional Documentation with screenshots
│   ├── API_REFERENCE.md                      # Human-readable endpoint, payload, and error contract reference
│   ├── openapi.json                          # Exported OpenAPI 3.1 specification (JSON)
│   ├── openapi.yaml                          # Exported OpenAPI 3.1 specification (YAML)
│   └── screenshots/                          # Swagger UI screenshots embedded in Stage 3 documentation
├── scripts/
│   ├── export_openapi.py    # Regenerates docs/openapi.json and docs/openapi.yaml from app code
│   └── seed_db.py           # Populates 5 sample movies, books, and games into SQLite
├── tests/
│   ├── __init__.py
│   └── test_media_api.py    # Automated Pytest unit test suite (9 tests, isolated temp DB)
├── requirements.txt         # Python dependencies
├── .gitignore               # Ignores virtual environments, caches, and local DB files
└── README.md                # User Guide (this file)
```

---

## 4. Setup & Running Locally

### Prerequisites

- **Python 3.10+** (`py --version` on Windows or `python3 --version` on macOS/Linux)

### Step 1: Clone the Repository & Create a Virtual Environment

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

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3 (Optional): Seed Sample Movies, Books & Games

```bash
python scripts/seed_db.py
```

### Step 4: Start the API Server

```bash
uvicorn app.main:app --reload
```

The server starts at **`http://127.0.0.1:8000`**. The SQLite database (`data/media_library.db`) is created automatically on startup.

### Step 5: Open the Interactive Swagger / OpenAPI Documentation

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`
- **Live OpenAPI JSON:** `http://127.0.0.1:8000/openapi.json`
- **Offline OpenAPI files:** [`docs/openapi.json`](docs/openapi.json) and [`docs/openapi.yaml`](docs/openapi.yaml)
- **Quick Reference Guide:** [`docs/API_REFERENCE.md`](docs/API_REFERENCE.md)
- **Stage 3 Combined Documentation (with Swagger UI Screenshots):** [`docs/STAGE3_DOCUMENTATION.md`](docs/STAGE3_DOCUMENTATION.md) | [Word Version (`.docx`)](docs/Stage3_Professional_Documentation.docx)

### Step 6: Run the Unit Test Suite

```bash
pytest -v
```

*(Tests run against a temporary SQLite database in pytest's `tmp_path`, so your real `data/media_library.db` is never modified.)*

---

## 5. Quick Example Requests

### Create a media item (`POST /api/v1/media`)
```bash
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
```

### List & filter media items (`GET /api/v1/media`)
```bash
curl "http://127.0.0.1:8000/api/v1/media?media_type=book&min_rating=8"
```

### Get a single item (`GET /api/v1/media/1`)
```bash
curl http://127.0.0.1:8000/api/v1/media/1
```

### Replace an item (`PUT /api/v1/media/1`)
```bash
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
```

### Partially update an item (`PATCH /api/v1/media/1`)
```bash
curl -X PATCH http://127.0.0.1:8000/api/v1/media/1 \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed",
    "rating": 10
  }'
```

### Delete an item (`DELETE /api/v1/media/1`)
```bash
curl -X DELETE http://127.0.0.1:8000/api/v1/media/1
```

---

## 6. API Design Choices

1. **URI Versioning (`/api/v1/media`):** Prefixing all routes with `/api/v1` allows future breaking schema changes (e.g., `/api/v2/media`) without breaking existing clients.
2. **Resource-Oriented Plural URLs (No Verbs):** Endpoints identify nouns (`/media`, `/media/{media_id}`) while HTTP methods express the action (`POST` to create, `GET` to read, `PUT` to replace, `PATCH` to partially update, `DELETE` to remove). Action-style URLs like `/deleteMedia` or `?action=delete` are intentionally avoided.
3. **Clear HTTP Status Code Contract (`200`, `201`, `400`, `404`):**
   - `201 Created` is returned whenever `POST /api/v1/media` inserts a new resource.
   - `200 OK` is returned for successful reads, updates, and deletions (with JSON confirmation).
   - `400 Bad Request` is returned for all input validation failures (via a custom `RequestValidationError` handler that replaces FastAPI's default `422` with a clearer, standardized `400` payload).
   - `404 Not Found` is returned whenever a requested `media_id` does not exist.
4. **Consistent JSON Error Envelope:** Every error returns `{ "error": { "code": "...", "message": "...", "details": [...] } }` so client developers only need one error parser across the entire API.
5. **Strict Input Validation & SQL Safety:** Pydantic validates enums (`media_type`, `status`), numeric ranges (`rating` 1–10, `release_year` 1000–2100), rejects blank strings and typos (`extra="forbid"`), and the repository layer uses parameterized SQL queries (`?` placeholders) exclusively to prevent SQL injection.
6. **Layered Separation of Concerns:** Splitting routing (`routes.py`), validation (`schemas.py`), persistence (`repository.py`), and database setup (`database.py`) keeps every file small, commented, and easy for a new developer to extend (for example, swapping SQLite for PostgreSQL only requires updating `database.py` and `repository.py`).
7. **Zero-Config Local Persistence with SQLite:** Using SQLite requires no separate database daemon, meaning any developer or grader can clone the project and run both the server and unit tests in under a minute.
