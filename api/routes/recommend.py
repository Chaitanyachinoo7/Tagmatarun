from __future__ import annotations

import json

import httpx
from fastapi import APIRouter, Header, HTTPException, Query

from api.cache import get_cache
from api.core.config import settings
from api.routes.deps import get_current_username
from api.schemas import RecommendRequest, RecommendResponse


router = APIRouter(prefix="/recommend", tags=["ai"])


@router.post("", response_model=RecommendResponse)
async def recommend(
    payload: RecommendRequest,
    authorization: str | None = Header(default=None, alias="Authorization"),
    token: str | None = Query(default=None),
) -> RecommendResponse:
    await get_current_username(authorization=authorization, token=token)

    cache = get_cache()
    cache_key = f"recommend:{payload.prompt}"
    cached = await cache.get_json(cache_key)
    if isinstance(cached, list) and all(isinstance(x, str) for x in cached):
        return RecommendResponse(items=cached[:12])

    if not settings.openai_api_key:
        raise HTTPException(status_code=503, detail="OpenAI not configured")

    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "model": settings.openai_model,
        "messages": [
            {
                "role": "system",
                "content": "Return 8 movie recommendations as a JSON array of strings. No extra keys.",
            },
            {"role": "user", "content": payload.prompt},
        ],
        "temperature": 0.7,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post("https://api.openai.com/v1/chat/completions", headers=headers, json=body)
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail=f"OpenAI error: {r.status_code}")
    data = r.json()
    content = data["choices"][0]["message"]["content"]
    try:
        items = json.loads(content)
    except Exception:
        raise HTTPException(status_code=502, detail="OpenAI returned non-JSON content")
    if not isinstance(items, list) or not all(isinstance(x, str) for x in items):
        raise HTTPException(status_code=502, detail="OpenAI returned invalid schema")
    await cache.set_json(cache_key, items[:12], ttl_seconds=3600)
    return RecommendResponse(items=items[:12])
