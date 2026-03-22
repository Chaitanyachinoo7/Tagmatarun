from __future__ import annotations

from fastapi import Header, HTTPException, Query

from api.core.security import decode_access_token


def _extract_bearer(authorization: str | None) -> str | None:
    if not authorization:
        return None
    parts = authorization.split(" ", 1)
    if len(parts) != 2:
        return None
    if parts[0].lower() != "bearer":
        return None
    token = parts[1].strip()
    return token or None


async def get_current_username(
    authorization: str | None = Header(default=None),
    token: str | None = Query(default=None),
) -> str:
    candidate = token or _extract_bearer(authorization)
    if not candidate:
        raise HTTPException(status_code=401, detail="missing token")
    try:
        return decode_access_token(candidate)
    except ValueError:
        raise HTTPException(status_code=401, detail="invalid token")

