from typing import Any

from app.redis_client import redis_client as r


def save(short_code: str, data: dict[str, Any]) -> None:
    _ = r.hset(short_code, mapping={key: str(value) for key, value in data.items()})


def get(short_code: str) -> dict:
    return r.hgetall(short_code)


def exists(short_code: str) -> bool:
    return bool(r.exists(short_code))


def delete(short_code: str) -> bool:
    return r.delete(short_code) != 0