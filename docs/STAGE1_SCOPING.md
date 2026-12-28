# Stage 1: Ideation and Scoping

## 1. Chosen API Idea & Problem Description

**Project Title:** Personal Media Library API (Movie / Book / Game Tracker)

Many people track the movies they want to watch, books they are reading, and games they are playing across scattered notes, spreadsheets, and separate apps. Because each medium lives in a different silo, it is difficult to maintain a single backlog, record progress statuses, rate finished titles, or search personal reviews in one place. The **Personal Media Library API** solves this problem by providing a clean, centralized RESTful backend for storing, organizing, filtering, updating, and removing movies, books, and games through a consistent JSON contract backed by SQLite.

---

## 2. Primary Resource

- **Resource Name:** `media` (plural collection URI: `/api/v1/media`)
- **Database Table:** `media_items`

---

## 3. Resource Field Specification

| Field | Type | Required | Constraints / Allowed Values | Description |
| :--- | :--- | :---: | :--- | :--- |
| `id` | `integer` | Auto | Auto-increment primary key (`>= 1`) | Unique identifier assigned by the database |
| `title` | `string` | Yes | 1–200 chars, non-blank | Name of the movie, book, or game |
| `media_type` | `string` (enum) | Yes | `movie`, `book`, `game` | Category of the media item |
| `creator` | `string` | Yes | 1–150 chars, non-blank | Author (book), director (movie), or studio (game) |
| `release_year` | `integer \| null` | No | `1000`–`2100` | Four-digit publication or release year |
| `genre` | `string \| null` | No | Max 100 chars | Primary genre label (e.g., `Science Fiction`) |
| `status` | `string` (enum) | No | `planned` (default), `in_progress`, `completed`, `dropped` | Personal progress status |
| `rating` | `integer \| null` | No | `1`–`10` | Personal rating score, or `null` if unrated |
| `notes` | `string \| null` | No | Max 1000 chars | Personal thoughts, bookmark, or mini-review |
| `created_at` | `string` | Auto | ISO-8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) | Timestamp when the record was created |
| `updated_at` | `string` | Auto | ISO-8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) | Timestamp when the record was last updated |

---

## 4. Planned CRUD Endpoints

| Operation | HTTP Method | Endpoint | Success Status | Error Statuses | Description |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Create** | `POST` | `/api/v1/media` | `201 Created` | `400 Bad Request` | Add a new movie, book, or game |
| **Read (All)** | `GET` | `/api/v1/media` | `200 OK` | `400 Bad Request` | List all media items (supports filtering & search) |
| **Read (One)** | `GET` | `/api/v1/media/{media_id}` | `200 OK` | `400`, `404` | Retrieve one item by ID |
| **Update (Full)** | `PUT` | `/api/v1/media/{media_id}` | `200 OK` | `400`, `404` | Replace all mutable fields of an item |
| **Update (Partial)** | `PATCH` | `/api/v1/media/{media_id}` | `200 OK` | `400`, `404` | Update specific fields (e.g., `status` or `rating`) |
| **Delete** | `DELETE` | `/api/v1/media/{media_id}` | `200 OK` | `400`, `404` | Permanently remove an item by ID |
| **Health Check** | `GET` | `/api/v1/health` | `200 OK` | — | Verify API server availability |

---

## 5. Chosen Tech Stack

- **Backend Framework:** Python + **FastAPI** (auto-generates interactive OpenAPI/Swagger documentation and validates inputs with Pydantic)
- **Database:** **SQLite** (zero external server setup; stores data cleanly in `data/media_library.db`)
- **Testing:** **Pytest** + FastAPI `TestClient` (`httpx`)
- **Documentation:** Interactive **Swagger UI** (`/docs`), **ReDoc** (`/redoc`), exported OpenAPI specs (`docs/openapi.json` & `docs/openapi.yaml`), and User Guide (`README.md`)
