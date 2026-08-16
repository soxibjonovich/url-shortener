from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class URLShortenRequest(BaseModel):
    url: HttpUrl = Field(frozen=True)
    custom_alias: str | None = Field(None, max_length=32)


class URLResponse(BaseModel):
    short_code: str
    short_url: str
    original_url: str


class ShortCodeData(BaseModel):
    shortcode: str
    original_url: str
    visits: int = 0
    created_at: datetime


class URLStatsResponse(BaseModel):
    short_code: str
    original_url: str
    visits: int
    created_at: datetime
