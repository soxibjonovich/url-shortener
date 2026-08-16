# URL Shortener — Technical Specification

Version: 0.1.0 (v1 — in-memory storage)

## 1. Purpose

Educational URL shortener built with Python + FastAPI. Storage starts in-memory (a `dict`) so no external dependencies are needed. Storage will be swapped for a real database in a later iteration.

## 2. Stack

- Python >= 3.13
- FastAPI >= 0.141
- Uvicorn (ASGI server)
- Pydantic v2 (schemas/validation)
- No database, no ORM in this version

## 3. Project Layout

```
url-shortener/
├── main.py                 # App entrypoint, router wiring
├── app/
│   ├── __init__.py
│   ├── schemas.py          # Pydantic request/response models
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── url.py      # Router with URL endpoints
│   ├── repository/
│   │   ├── __init__.py
│   │   └── url_repository.py   # In-memory storage
│   └── services/
│       ├── __init__.py
│       └── url_service.py      # Business logic
```

## 4. Data Model

Single entity, stored as a `dict` keyed by `short_code`.

```python
{
    "short_code": str,  # e.g. "a1B2c"
    "original_url": str,  # the URL to redirect to
    "visits": int,  # click counter, starts at 0
    "created_at": datetime,  # UTC timestamp
}
```

### Short code rules

- Alphabet: base62 — `A-Z`, `a-z`, `0-9`.
- Auto-generated codes: length 6.
- Custom aliases (optional, user-supplied): allowed chars `[a-zA-Z0-9_-]`, length 1–32.
- Collisions must be handled: regenerate until unique.

## 5. API Contract

Base path: `/api/v1`

### 5.1 `POST /api/v1/shorten`

Shorten a URL. Optionally accepts a custom alias.

Request body:

```json
{
  "url": "https://example.com/long/path",
  "custom_alias": "my-link"        // optional
}
```

Responses:

- `201 Created` — body:

  ```json
  {
    "short_code": "my-link",
    "short_url": "http://localhost:8000/api/v1/my-link",
    "original_url": "https://example.com/long/path"
  }
  ```

- `400 Bad Request` — invalid URL format or invalid alias characters.
- `409 Conflict` — custom alias already taken.

### 5.2 `GET /api/v1/{short_code}`

Redirect to the original URL.

- `307 Temporary Redirect` — `Location` header = `original_url`; increments `visits`.
- `404 Not Found` — unknown short code.
- `400 Bad Request` — malformed short code (invalid characters).
- `GET /api/v1/` (root) — must NOT be treated as a short code; return `404`.

### 5.3 `GET /api/v1/stats/{short_code}`

Read stats for a short code. Does NOT increment `visits`.

- `200 OK` — body:

  ```json
  {
    "short_code": "my-link",
    "original_url": "https://example.com/long/path",
    "visits": 3,
    "created_at": "2026-08-15T12:00:00Z"
  }
  ```

- `404 Not Found` — unknown short code.

## 6. Error Responses

All errors use FastAPI's default `HTTPException` format:

```json
{
  "detail": "Human readable message"
}
```

Required detail messages:

- `"Alias already taken"` → 409
- `"Short code not found"` → 404
- `"Invalid short code"` → 400

## 7. Components

### 7.1 `app/repository/url_repository.py` — `URLRepository`

Thin storage wrapper over a plain `dict`. Interface:

- `save(short_code: str, data: dict) -> None`
- `get(short_code: str) -> dict | None`
- `exists(short_code: str) -> bool`
- `delete(short_code: str) -> bool`

### 7.2 `app/services/url_service.py` — `URLService`

Owns all business logic. Constructor takes a `URLRepository`. Raises domain exceptions that the route layer maps to HTTP errors:

- `AliasConflictError` → 409
- `ShortCodeNotFoundError` → 404

Methods:

- `shorten(original_url: str, custom_alias: str | None) -> dict`
  - Uses alias if given, else generates a 6-char base62 code (regenerates on collision).
  - Sets `visits = 0`, `created_at = datetime.now(timezone.utc)`.
  - Persists via repository, returns the stored dict.
- `resolve(short_code: str) -> dict`
  - Loads record, increments `visits`, persists, returns record.
  - Raises `ShortCodeNotFoundError` if missing.
- `get_stats(short_code: str) -> dict`
  - Returns record without incrementing.
  - Raises `ShortCodeNotFoundError` if missing.

### 7.3 `app/api/v1/url.py` — router

- Creates singleton `URLRepository` + `URLService`.
- Maps domain exceptions to HTTP status codes.
- `POST /shorten` returns `URLResponse` with `201`.
- `GET /{short_code}` returns `RedirectResponse(url=..., status_code=307)`.
- `GET /stats/{short_code}` returns `URLStatsResponse`.
- Validates short code charset in routes; route ordering: `/stats/{short_code}` must be declared BEFORE `/{short_code}`.

### 7.4 `app/schemas.py`

- `URLShortenRequest` — `url: HttpUrl`, `custom_alias: str | None` (validated pattern).
- `URLResponse` — `short_code`, `short_url`, `original_url`.
- `URLStatsResponse` — `short_code`, `original_url`, `visits`, `created_at`.

### 7.5 `main.py`

```python
app = FastAPI()
app.include_router(url_router, prefix="/api/v1")
```

Keep the existing `app = FastAPI()`; add router wiring.

## 8. Base URL for `short_url`

Build dynamically from the incoming request:

- Scheme + host + port from request headers (e.g. `http://localhost:8000`).
- Result: `{base}/api/v1/{short_code}`.

## 9. Out of Scope (v1)

- Database persistence / restart durability
- Auth / rate limiting
- Expiration / TTL
- Click analytics beyond the counter
- Frontend / API docs customization

## 10. Suggested Build Order

1. Schemas (`schemas.py`)
2. Repository (`url_repository.py`)
3. Service (`url_service.py`)
4. Router (`url.py`)
5. Wiring (`main.py`)
6. Test: `uvicorn main:app --reload`, then hit endpoints via `test_main.http`

## 11. Verification Checklist

- [ ] `POST /api/v1/shorten` returns `201` with a working short URL
- [ ] Custom alias that already exists returns `409`
- [ ] `GET /api/v1/{short_code}` redirects (307) and increments visits
- [ ] Unknown code returns `404`
- [ ] `GET /api/v1/stats/{short_code}` shows correct `visits` and does not increment
