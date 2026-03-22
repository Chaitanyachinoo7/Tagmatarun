from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from api.db import init_db
from api.routes import auth, health, media, recommend, stream


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="movie-faster", lifespan=lifespan)

Instrumentator().instrument(app).expose(app, include_in_schema=False)


app.include_router(health.router)
app.include_router(auth.router)
app.include_router(media.router)
app.include_router(stream.router)
app.include_router(recommend.router)

