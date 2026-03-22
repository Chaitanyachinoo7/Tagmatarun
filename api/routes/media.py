from __future__ import annotations

import os
from pathlib import Path

from fastapi import APIRouter, Header, Query

from api.core.config import settings
from api.routes.deps import get_current_username


router = APIRouter(prefix="/media", tags=["media"])


@router.get("/list")
async def list_media(
    authorization: str | None = Header(default=None, alias="Authorization"),
    token: str | None = Query(default=None),
) -> dict[str, list[str]]:
    await get_current_username(authorization=authorization, token=token)
    root = Path(settings.media_dir).resolve()
    if not root.exists():
        return {"items": []}
    items: list[str] = []
    for p in sorted(root.glob("**/*")):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".mp4", ".mkv", ".webm"}:
            continue
        rel = os.path.relpath(str(p), str(root))
        items.append(rel.replace("\\\\", "/"))
    return {"items": items}
