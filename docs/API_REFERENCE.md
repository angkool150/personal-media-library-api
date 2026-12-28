# Technical API Reference (The Contract)

> **Interactive OpenAPI / Swagger UI:** Start the server and open **`http://127.0.0.1:8000/docs`** (Swagger UI) or **`http://127.0.0.1:8000/redoc`** (ReDoc).  
> **Machine-Readable OpenAPI 3.1 Specs:** Included in this repository at [`docs/openapi.json`](openapi.json) and [`docs/openapi.yaml`](openapi.yaml).

**Base URL (local):** `http://127.0.0.1:8000`  
**Content-Type:** `application/json`

---

## 1. Endpoint Overview

| Method | Endpoint | Purpose | Success Status |
| :--- | :--- | :--- | :---: |
| `GET` | `/` | Root metadata and links to docs/endpoints | `200 OK` |
| `GET` | `/api/v1/health` | Verify API server availability | `200 OK` |
| `POST` | `/api/v1/media` | Create a new movie, book, or game | `201 Created` |
| `GET` | `/api/v1/media` | List all media items (with optional filters) | `200 OK` |
| `GET` | `/api/v1/media/{media_id}` | Fetch a single media item by ID | `200 OK` |
| `PUT` | `/api/v1/media/{media_id}` | Fully replace an existing media item | `200 OK` |
| `PATCH` | `/api/v1/media/{media_id}` | Partially update fields on an existing media item | `200 OK` |
| `DELETE` | `/api/v1/media/{media_id}` | Permanently delete a media item | `200 OK` |

---

## 2. Endpoint Details

### `POST /api/v1/media` — Create a Media Item

**Request Body (`application/json`):**
- **Required fields:** `title`, `media_type` (`movie` | `book` | `game`), `creator`
- **Optional fields:** `release_year` (`1000`–`2100`), `genre`, `status` (default: `planned`), `rating` (`1`–`10`), `notes`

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

**Success Response — `201 Created`:**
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

---

### `GET /api/v1/media` — List All Media Items

**Optional Query Parameters:**

| Parameter | Type | Example | Description |
| :--- | :--- | :--- | :--- |
| `media_type` | enum | `?media_type=movie` | Filter by `movie`, `book`, or `game` |
| `status` | enum | `?status=completed` | Filter by `planned`, `in_progress`, `completed`, or `dropped` |
| `genre` | string | `?genre=Science%20Fiction` | Case-insensitive exact genre match |
| `min_rating` | integer (`1`–`10`) | `?min_rating=8` | Return items rated `>= min_rating` |
| `search` | string | `?search=Nolan` | Case-insensitive search across `title`, `creator`, and `notes` |

**Success Response — `200 OK`:**
```json
{
  "total": 1,
  "items": [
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
  ]
}
```

---

### `GET /api/v1/media/{media_id}` — Get One Media Item

**Path Parameter:** `media_id` (positive integer `>= 1`)

**Success Response — `200 OK`:** Returns the single `MediaResponse` JSON object.

---

### `PUT /api/v1/media/{media_id}` — Replace a Media Item

**Path Parameter:** `media_id` (positive integer `>= 1`)  
**Request Body:** Full `MediaUpdate` JSON object containing all required fields (`title`, `media_type`, `creator`). Any omitted optional fields reset to their defaults (`null` or `status: "planned"`).

```json
{
  "title": "Dune: Part One",
  "media_type": "movie",
  "creator": "Denis Villeneuve",
  "release_year": 2021,
  "genre": "Science Fiction",
  "status": "completed",
  "rating": 10,
  "notes": "Stunning cinematography and score."
}
```

**Success Response — `200 OK`:** Returns the updated `MediaResponse` JSON object.

---

### `PATCH /api/v1/media/{media_id}` — Partially Update a Media Item

**Path Parameter:** `media_id` (positive integer `>= 1`)  
**Request Body:** One or more mutable fields to modify (empty JSON `{}` returns `400 Bad Request`).

```json
{
  "status": "completed",
  "rating": 10
}
```

**Success Response — `200 OK`:** Returns the updated `MediaResponse` JSON object with untouched fields preserved.

---

### `DELETE /api/v1/media/{media_id}` — Delete a Media Item

**Path Parameter:** `media_id` (positive integer `>= 1`)

**Success Response — `200 OK`:**
```json
{
  "message": "Media item deleted successfully.",
  "deleted_id": 1
}
```

---

## 3. Error Handling Contract

Every error response uses the same structured JSON envelope under the top-level `"error"` key so clients can handle failures predictably.

### `400 Bad Request` — Validation Error
Returned when required fields are missing, types/ranges are invalid (e.g., `rating: 15`), unknown fields are supplied, or invalid query/path values are passed.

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

### `400 Bad Request` — Business Rule Error
Returned when a `PATCH` request body is empty (`{}`) or attempts to set a required field to `null`.

```json
{
  "error": {
    "code": "BAD_REQUEST",
    "message": "At least one field must be provided for a partial update."
  }
}
```

### `404 Not Found`
Returned when the requested `media_id` does not exist in the database (or when requesting an unknown route).

```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Media item with id 999 was not found."
  }
}
```
