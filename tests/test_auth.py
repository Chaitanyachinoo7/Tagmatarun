import uuid

import httpx
import pytest

from api.db import init_db
from api.main import app


@pytest.mark.asyncio
async def test_register_and_login() -> None:
    await init_db()
    transport = httpx.ASGITransport(app=app)
    username = f"u_{uuid.uuid4().hex[:8]}"
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/auth/register", json={"username": username, "password": "password123"})
        assert r.status_code == 200
        token = r.json()["access_token"]
        assert isinstance(token, str) and token

        r2 = await client.post("/auth/login", json={"username": username, "password": "password123"})
        assert r2.status_code == 200
