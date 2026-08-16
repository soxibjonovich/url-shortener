from fastapi import APIRouter, HTTPException, status
from fastapi.responses import RedirectResponse

from app import schemas
from app.services import url as url_service

router = APIRouter()


@router.get("/{short_code}")
def get_original_url_by_short_code(short_code: str):
    url = url_service.resolve(short_code)
    if url is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Short code not found"
        )
    return RedirectResponse(url=url["original_url"])


@router.post("/shorten", status_code=201)
def create_short_code(
    data: schemas.URLShortenRequest,
):
    if data.custom_alias and url_service.is_short_code_exists(data.custom_alias):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Alias already taken"
        )

    result = url_service.shorten(data.url.encoded_string(), data.custom_alias)
    return schemas.URLResponse(
        short_code=result.shortcode,
        short_url=f"/api/{result.shortcode}",
        original_url=result.original_url,
    )


@router.get("/stats/{short_code}", response_model=schemas.URLStatsResponse)
def get_stats(short_code: str):
    data = url_service.get_stats(short_code)
    if data == {}:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Short code not found"
        )
    return schemas.URLStatsResponse(
        short_code=data["shortcode"],
        original_url=data["original_url"],
        visits=data["visits"],
        created_at=data["created_at"],
    )
