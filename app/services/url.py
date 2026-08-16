import random
import string
from datetime import datetime

from app import schemas
from app.repository import url as url_repository


def is_short_code_exists(alias: str) -> bool:
    return url_repository.exists(alias)


def resolve(short_code: str) -> dict | None:
    data = url_repository.get(short_code)
    if data == {}:
        return None

    data["visits"] = str(int(data["visits"]) + 1)
    url_repository.save(short_code=data["shortcode"], data=data)
    
    return data


def _create_short_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    result = ""

    for _ in range(length):
        result += random.choice(chars)

    return result


def shorten(original_url: str, custom_alias: str | None) -> schemas.ShortCodeData:
    if not custom_alias:
        custom_alias = _create_short_code()

    data = schemas.ShortCodeData(
        shortcode=custom_alias,
        original_url=original_url,
        visits=0,
        created_at=datetime.now(),
    )

    url_repository.save(custom_alias, data.model_dump())

    return data


def get_stats(short_code: str) -> dict:
    return url_repository.get(short_code)
