from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from api.core.security import create_access_token, hash_password, verify_password
from api.db import db
from api.schemas import LoginRequest, RegisterRequest, TokenResponse


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse)
async def register(payload: RegisterRequest) -> TokenResponse:
    conn = await db.connect()
    try:
        cursor = await conn.execute(
            "SELECT id FROM users WHERE username = ?", (payload.username,)
        )
        row = await cursor.fetchone()
        await cursor.close()
        if row is not None:
            raise HTTPException(status_code=409, detail="username already exists")
        await conn.execute(
            "INSERT INTO users(username, password_hash, created_at) VALUES(?, ?, ?)",
            (
                payload.username,
                hash_password(payload.password),
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        await conn.commit()
    finally:
        await conn.close()
    return TokenResponse(access_token=create_access_token(payload.username))


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest) -> TokenResponse:
    conn = await db.connect()
    try:
        cursor = await conn.execute(
            "SELECT username, password_hash FROM users WHERE username = ?", (payload.username,)
        )
        row = await cursor.fetchone()
        await cursor.close()
    finally:
        await conn.close()
    if row is None:
        raise HTTPException(status_code=401, detail="invalid credentials")
    if not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="invalid credentials")
    return TokenResponse(access_token=create_access_token(payload.username))
