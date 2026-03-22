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

    if not settings.gemini_api_key:
        raise HTTPException(status_code=503, detail="Gemini not configured")

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent?key={settings.gemini_api_key}"
    )
    body = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "Return 8 movie recommendations as a JSON array of strings. "
                            "No extra keys. No markdown. Just the raw JSON array.\n\n"
                            + payload.prompt
                        )
                    }
                ]
            }
        ],
        "generationConfig": {"temperature": 0.7},
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(url, json=body)
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail=f"Gemini error: {r.status_code}")
    data = r.json()
    try:
        content = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        # strip markdown code fences if present
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()
        items = json.loads(content)
    except Exception:
        raise HTTPException(status_code=502, detail="Gemini returned non-JSON content")
    if not isinstance(items, list) or not all(isinstance(x, str) for x in items):
        raise HTTPException(status_code=502, detail="Gemini returned invalid schema")
    await cache.set_json(cache_key, items[:12], ttl_seconds=3600)
    return RecommendResponse(items=items[:12])
