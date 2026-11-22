# url-shortener

A simple URL shortener API built with FastAPI and Redis. You send a long URL and get a short code back; opening the short code redirects to the original URL.

## Demo

<!-- TODO: add a screenshot or GIF -->

## Features

- `POST /api/shorten`: create a short code for a URL, with an optional `custom_alias`.
- `GET /api/{short_code}`: redirect to the original URL and add one to the visit counter.
- `GET /api/stats/{short_code}`: show the original URL, visit count and creation time.
- Returns `409` if a custom alias is already taken, and `404` for an unknown code.
- Auto-generated codes are 6 random letters and digits.
- Data is stored in Redis hashes. The alias is reserved with `HSETNX` and visits are counted with `HINCRBY`, so both are atomic operations.
- The code is split into router, service and repository layers.

Example:

```
POST /api/shorten
{"url": "https://example.com/some/long/path", "custom_alias": "my-link"}

201 Created
{"short_code": "my-link", "short_url": "/api/my-link", "original_url": "https://example.com/some/long/path"}
```

Known limits: Redis must be running (there is no fallback), the host and port are fixed to `localhost:6379` in `app/redis_client.py`, and there are no tests yet. `spec.md` is the original design plan and differs from the current code in places (for example the `/api/v1` prefix).

## Tech stack

- Python 3.13, managed with [uv](https://docs.astral.sh/uv/)
- FastAPI, Uvicorn, Pydantic
- Redis (`redis-py`)
- Pyrefly (type checker)

## How to run

You need Python 3.13+, uv and Redis.

```bash
uv sync
redis-server                       # in a separate terminal
uv run uvicorn main:app --reload   # http://127.0.0.1:8000/docs
uv run pyrefly check .             # optional type check
```

No environment variables are read; Redis is expected on `localhost:6379`.

## Project structure

```
main.py             FastAPI app, router mounted at /api
app/api/            routes
app/services/       business logic
app/repository/     Redis storage
app/schemas.py      Pydantic models
spec.md             original design notes
```

## What I learned

<!-- TODO: write 2–4 sentences in your own words -->
