from datetime import datetime

from pydantic import BaseModel, HttpUrl, Field, field_validator


class URLShortenRequest(BaseModel):
    url: HttpUrl = Field(frozen=True)
    custom_alias: str | None = Field(None, max_length=32)

    @field_validator("url")
    def url_not_empty(cls, v: HttpUrl) -> HttpUrl:
        # checking V (url) for existence
        if not v:
            # custom error message
            raise ValueError("Url cannot be empty")
        return v


class URLResponse(BaseModel):
    short_code: str
    short_url: str
    original: str


class ShortCodeData(BaseModel):
    shortcode: str
    original_url: str
    visits: int = 0
    created_at: datetime
