import random
import string
from datetime import datetime

from app import schemas
from app.repository import url as url_repository


def resolve(short_code: str) -> dict | None:
    data = url_repository.get(short_code)
    if data == {}:
        return None

    data["visits"] = str(url_repository.increment_visits(short_code))

    return data


def _create_short_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    result = ""

    for _ in range(length):
        result += random.choice(chars)

    return result


def shorten(original_url: str, custom_alias: str | None) -> schemas.ShortCodeData | None:
    if not custom_alias:
        custom_alias = _create_short_code()

    data = schemas.ShortCodeData(
        shortcode=custom_alias,
        original_url=original_url,
        visits=0,
        created_at=datetime.now(),
    )

    if not url_repository.save(custom_alias, data.model_dump()):
        return None

    return data


def get_stats(short_code: str) -> dict:
    return url_repository.get(short_code)
