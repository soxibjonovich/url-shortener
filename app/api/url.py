from fastapi import APIRouter, HTTPException, status
from fastapi.responses import RedirectResponse

from app import schemas
from app.services import url as url_service

router = APIRouter()


@router.get("/{short_code}")
async def get_original_url_by_short_code(short_code: str):
    if not url_service.is_short_code_exists(short_code):
        raise HTTPException(detail="Not Found", status_code=404)
    url = url_service.resolve(short_code)
    return RedirectResponse(url=url["original_url"])


@router.post("/shorten", status_code=201)
async def create_short_code(
    data: schemas.URLShortenRequest,
):
    if data.custom_alias:
        if url_service.is_short_code_exists(data.custom_alias):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Alias already used"
            )

    result = url_service.shorten(data.url.encoded_string(), data.custom_alias)
    return result


@router.get("/stats/{short_code}")
async def get_stats(short_code: str):
    if not url_service.is_short_code_exists(short_code):
        raise HTTPException(detail="Not Found", status_code=404)
    url = url_service.get_url(short_code)
    return url
