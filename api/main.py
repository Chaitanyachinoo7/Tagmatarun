from __future__ import annotations

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from api.db import init_db
from api.routes import auth, health, media, recommend, stream


app = FastAPI(title="movie-faster")


@app.on_event("startup")
async def _startup() -> None:
    await init_db()
    Instrumentator().instrument(app).expose(app, include_in_schema=False)


app.include_router(health.router)
app.include_router(auth.router)
app.include_router(media.router)
app.include_router(stream.router)
app.include_router(recommend.router)

