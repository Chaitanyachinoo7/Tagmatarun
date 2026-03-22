from __future__ import annotations

import mimetypes
from pathlib import Path
from typing import AsyncIterator

import httpx
from fastapi import APIRouter, Header, HTTPException, Query, Response
from fastapi.responses import StreamingResponse

from api.core.config import settings
from api.routes.deps import get_current_username
from api.utils.range import parse_range_header
from api.utils.ssrf import is_safe_remote_url


router = APIRouter(prefix="/stream", tags=["stream"])


async def _file_iterator(path: Path, start: int, length: int, chunk_size: int = 1024 * 1024) -> AsyncIterator[bytes]:
    with path.open("rb") as f:
        f.seek(start)
        remaining = length
        while remaining > 0:
            chunk = f.read(min(chunk_size, remaining))
            if not chunk:
                break
            remaining -= len(chunk)
            yield chunk


@router.get("/local")
async def stream_local(
    path: str = Query(min_length=1),
    range_header: str | None = Header(default=None, alias="Range"),
    token: str | None = Query(default=None),
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> Response:
    await get_current_username(authorization=authorization, token=token)

    root = Path(settings.media_dir).resolve()
    target = (root / path).resolve()
    if not str(target).startswith(str(root)):
        raise HTTPException(status_code=400, detail="invalid path")
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="not found")

    size = target.stat().st_size
    media_type = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
    headers = {"Accept-Ranges": "bytes"}

    if range_header:
        try:
            r = parse_range_header(range_header, size)
        except ValueError:
            return Response(status_code=416, headers={"Content-Range": f"bytes */{size}"})
        headers.update(
            {
                "Content-Range": f"bytes {r.start}-{r.end}/{size}",
                "Content-Length": str(r.length),
            }
        )
        return StreamingResponse(
            _file_iterator(target, r.start, r.length),
            status_code=206,
            media_type=media_type,
            headers=headers,
        )

    headers["Content-Length"] = str(size)
    return StreamingResponse(
        _file_iterator(target, 0, size),
        status_code=200,
        media_type=media_type,
        headers=headers,
    )


@router.get("/remote")
async def stream_remote(
    url: str = Query(min_length=8),
    range_header: str | None = Header(default=None, alias="Range"),
    token: str | None = Query(default=None),
    authorization: str | None = Header(default=None, alias="Authorization"),
) -> Response:
    await get_current_username(authorization=authorization, token=token)

    if not is_safe_remote_url(url):
        raise HTTPException(status_code=400, detail="unsafe url")

    upstream_headers: dict[str, str] = {}
    if range_header:
        upstream_headers["Range"] = range_header

    client = httpx.AsyncClient(follow_redirects=True, timeout=None)
    req = client.build_request("GET", url, headers=upstream_headers)
    upstream = await client.send(req, stream=True)
    if upstream.status_code >= 400:
        await upstream.aclose()
        await client.aclose()
        raise HTTPException(status_code=502, detail=f"upstream error: {upstream.status_code}")

    response_headers: dict[str, str] = {}
    if "accept-ranges" in upstream.headers:
        response_headers["Accept-Ranges"] = upstream.headers["accept-ranges"]
    else:
        response_headers["Accept-Ranges"] = "bytes"

    for k in ("content-type", "content-length", "content-range"):
        if k in upstream.headers:
            response_headers[k.title()] = upstream.headers[k]

    async def iterator() -> AsyncIterator[bytes]:
        try:
            async for chunk in upstream.aiter_bytes(chunk_size=1024 * 1024):
                yield chunk
        finally:
            await upstream.aclose()
            await client.aclose()

    status = 206 if upstream.status_code == 206 else 200
    media_type = upstream.headers.get("content-type")
    return StreamingResponse(iterator(), status_code=status, media_type=media_type, headers=response_headers)

