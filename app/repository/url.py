FAKE_DB: dict[str, dict] = {}


def save(short_code: str, data: dict) -> None:
    FAKE_DB[short_code] = data


def get(short_code: str) -> dict | None:
    return FAKE_DB.get(short_code)


def exists(short_code: str) -> bool:
    return short_code in FAKE_DB


def delete(short_code: str) -> bool:
    return FAKE_DB.pop(short_code, None) is not None
