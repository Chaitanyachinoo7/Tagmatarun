from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Protocol

import redis.asyncio as redis

from api.core.config import settings
from api.db import db


class Cache(Protocol):
    async def get_json(self, key: str) -> Any | None: ...
    async def set_json(self, key: str, value: Any, ttl_seconds: int | None) -> None: ...


@dataclass(frozen=True)
class SQLiteCache:
    async def get_json(self, key: str) -> Any | None:
        now = int(time.time())
        conn = await db.connect()
        try:
            cursor = await conn.execute(
                "SELECT value, expires_at FROM cache WHERE key = ?", (key,)
            )
            row = await cursor.fetchone()
            await cursor.close()
            if row is None:
                return None
            expires_at = row["expires_at"]
            if expires_at is not None and int(expires_at) <= now:
                await conn.execute("DELETE FROM cache WHERE key = ?", (key,))
                await conn.commit()
                return None
            return json.loads(row["value"])
        finally:
            await conn.close()

    async def set_json(self, key: str, value: Any, ttl_seconds: int | None) -> None:
        expires_at = None
        if ttl_seconds is not None:
            expires_at = int(time.time()) + int(ttl_seconds)
        conn = await db.connect()
        try:
            await conn.execute(
                "INSERT INTO cache(key, value, expires_at) VALUES(?, ?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value, expires_at=excluded.expires_at",
                (key, json.dumps(value), expires_at),
            )
            await conn.commit()
        finally:
            await conn.close()


@dataclass(frozen=True)
class RedisCache:
    client: redis.Redis

    async def get_json(self, key: str) -> Any | None:
        raw = await self.client.get(key)
        if raw is None:
            return None
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8")
        return json.loads(raw)

    async def set_json(self, key: str, value: Any, ttl_seconds: int | None) -> None:
        payload = json.dumps(value)
        if ttl_seconds is None:
            await self.client.set(key, payload)
        else:
            await self.client.set(key, payload, ex=int(ttl_seconds))


def get_cache() -> Cache:
    backend = settings.cache_backend.strip().lower()
    if backend == "redis":
        if not settings.redis_url:
            raise RuntimeError("REDIS_URL is required when CACHE_BACKEND=redis")
        return RedisCache(client=redis.from_url(settings.redis_url))
    return SQLiteCache()
