# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
uv sync                          # install dependencies
uv run uvicorn main:app --reload # run dev server (http://127.0.0.1:8000)
uv run pyrefly check .           # type check
```

No test suite exists yet. `test_main.http` is a stale scratch file (hits `/` and `/hello/User`, endpoints that don't exist in the current app) — don't treat it as documentation of the API.

## Architecture

This is an educational FastAPI project deliberately structured with **parallel, independently-versioned API implementations** rather than a single evolving codebase. `spec.md` documents the original v1 design intent (worth reading for the intended data model and error contract).

### Versioning mechanism (`main.py`)

`main.py` drives everything off a single `VERSIONS = [1, 2]` list:

- For each version `N`, it dynamically imports `app.api.v{N}.url` and mounts its `router` at `/api/v{N}`.
- `/docs` is a hand-rolled Swagger UI page (default `docs_url` is disabled) that renders a multi-URL dropdown, one entry per version.
- `/openapi-v{N}.json` is generated per version by filtering the full app's combined OpenAPI schema down to routes tagged `vN`.

**To add a new version**, follow the existing per-version file quartet and register it in `VERSIONS`:
```
app/api/v{N}/url.py          # router
app/services/url_v{N}.py     # business logic (module-level functions, not a class)
app/repository/url_v{N}.py   # storage
app/schemas_v{N}.py          # Pydantic models
```
(v1 breaks this naming convention slightly — its service/schema modules are `url.py`/`schemas.py` with no `_v1` suffix; v2+ use the `_v{N}` suffix.)

### Per-version layering

Each version is a self-contained router → service → repository stack:

- **Repository** (`app/repository/url*.py`): a module-level `FAKE_DB: dict[str, dict]` — in-memory only, lost on restart, and **not shared across versions**. Shortening a URL via `/api/v1/shorten` is invisible to `/api/v2/*` and vice versa.
- **Service**: plain functions (no service class/DI), operating on the repository module directly.
- **Router**: owns HTTP-level concerns — status codes, `HTTPException` mapping, route validation.

### v1 vs v2 divergence

v2 is the corrected version of v1's logic, not an additive change — the two are separately maintained duplicates:

- v1's `get_stats()` (`app/services/url.py`) is a stub that always returns `{}`, ignoring the fetched record — `GET /api/v1/stats/{short_code}` is currently broken. v2's equivalent returns the record correctly.
- v1's router returns the raw `ShortCodeData` object from `create_short_code` with no `response_model`, so the `URLResponse` schema in `app/schemas.py` (which also has a stray `original` field instead of `original_url`) isn't actually enforced or matched. v2's router explicitly constructs and returns `schemas.URLResponse(...)`.
- Route order in both versions is `/{short_code}` → `/shorten` → `/stats/{short_code}`. This is safe as written (`/stats/{short_code}` is two path segments, so it can't be shadowed by the single-segment `/{short_code}` route) — don't "fix" this without reason.

When editing one version's bug, check whether the same bug exists in the other version before assuming it's fixed everywhere.
