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

FastAPI URL shortener, single non-versioned implementation. `spec.md` documents the original v1 design intent (worth reading for the intended data model and error contract).

Prior parallel-versioned (v1/v2) history was collapsed into this single implementation — the corrected (former v2) logic is what's checked in now. See git history for the earlier v1 bugs and the refactor that fixed them.

Router → service → repository stack:

- **Repository** (`app/repository/url.py`): a module-level `FAKE_DB: dict[str, dict]` — in-memory only, lost on restart.
- **Service** (`app/services/url.py`): plain functions (no service class/DI), operating on the repository module directly.
- **Router** (`app/api/url.py`): owns HTTP-level concerns — status codes, `HTTPException` mapping, route validation. Mounted at `/api` in `main.py`.

Route order is `/{short_code}` → `/shorten` → `/stats/{short_code}`. This is safe as written (`/stats/{short_code}` is two path segments, so it can't be shadowed by the single-segment `/{short_code}` route) — don't "fix" this without reason.
