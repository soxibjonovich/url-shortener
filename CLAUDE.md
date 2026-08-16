# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
uv sync                          # install dependencies
redis-server                     # required — app has no in-memory fallback
uv run uvicorn main:app --reload # run dev server (http://127.0.0.1:8000)
uv run pyrefly check .           # type check
```

No test suite exists yet. `test_main.http` is a stale scratch file (hits `/` and `/hello/User`, endpoints that don't exist in the current app) — don't treat it as documentation of the API.

## Architecture

FastAPI URL shortener, single non-versioned implementation. `spec.md` documents the original v1 design intent (worth reading for the intended data model and error contract) — field names there (`short_code`) differ from internal storage (`shortcode`); the router maps between them.

Prior parallel-versioned (v1/v2) history was collapsed into this single implementation — the corrected (former v2) logic is what's checked in now. See git history for the earlier v1 bugs and the refactor that fixed them.

Redis is the primary data store, not a cache — there is no in-memory fallback, the app requires a running Redis instance. `app/redis_client.py` holds the connection singleton (hardcoded `localhost:6379`, no env config yet).

Router → service → repository stack:

- **Repository** (`app/repository/url.py`): each short code is a Redis hash, all fields stored as strings (Redis has no native int/datetime type). `save()` reserves the code atomically via `HSETNX` before writing the rest of the hash, so two concurrent writes to the same custom alias can't race — the loser gets `False` back instead of silently overwriting. `increment_visits()` uses atomic `HINCRBY` rather than read-modify-write, for the same reason.
- **Service** (`app/services/url.py`): plain functions (no service class/DI), operating on the repository module directly. Callers doing type-sensitive work (e.g. the stats route) get raw string values back from the repository and rely on pydantic response models to coerce them.
- **Router** (`app/api/url.py`): owns HTTP-level concerns — status codes, `HTTPException` mapping, route validation. Mounted at `/api` in `main.py`.

Route order is `/{short_code}` → `/shorten` → `/stats/{short_code}`. This is safe as written (`/stats/{short_code}` is two path segments, so it can't be shadowed by the single-segment `/{short_code}` route) — don't "fix" this without reason.
