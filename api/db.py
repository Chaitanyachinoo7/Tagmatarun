from __future__ import annotations

import os
from dataclasses import dataclass

import aiosqlite

from api.core.config import settings


def _sqlite_path_from_database_url(database_url: str) -> str:
    if not database_url.startswith("sqlite+aiosqlite:///"):
        raise ValueError("DATABASE_URL must start with sqlite+aiosqlite:///")
    return database_url.replace("sqlite+aiosqlite:///", "", 1)


@dataclass(frozen=True)
class Database:
    path: str

    async def connect(self) -> aiosqlite.Connection:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        conn = await aiosqlite.connect(self.path)
        conn.row_factory = aiosqlite.Row
        await conn.execute("PRAGMA journal_mode=WAL")
        await conn.execute("PRAGMA foreign_keys=OFF")
        return conn


db = Database(path=_sqlite_path_from_database_url(settings.database_url))


async def init_db() -> None:
    conn = await db.connect()
    try:
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              username TEXT NOT NULL UNIQUE,
              password_hash TEXT NOT NULL,
              created_at TEXT NOT NULL
            )
            """
        )
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cache (
              key TEXT PRIMARY KEY,
              value TEXT NOT NULL,
              expires_at INTEGER
            )
            """
        )
        await conn.commit()
    finally:
        await conn.close()

