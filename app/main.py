from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.core.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield
    await engine.dispose()


app = FastAPI(
    title="Inforce Chat API",
    description="REST API for chatting with OpenAI models with conversation history",
    version="1.0.0",
    lifespan=lifespan,
)
