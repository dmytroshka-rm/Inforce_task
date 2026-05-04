import uuid
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.core.database import get_session
from app.models.chat_session import ChatSession
from app.models.message import Message
from app.services.openai_service import OpenAIService, get_openai_service


@pytest.fixture
def session_id() -> uuid.UUID:
    return uuid.uuid4()


@pytest.fixture
def now() -> datetime:
    return datetime.now(timezone.utc)


@pytest.fixture
def mock_db() -> AsyncMock:
    return AsyncMock()


@pytest.fixture
def mock_openai_service() -> AsyncMock:
    return AsyncMock(spec=OpenAIService)


@pytest.fixture
def mock_chat_session(session_id: uuid.UUID, now: datetime) -> ChatSession:
    session = MagicMock(spec=ChatSession)
    session.id = session_id
    session.title = "Test Chat"
    session.model_name = "gpt-4o-mini"
    session.created_at = now
    session.updated_at = now
    session.messages = []
    return session


@pytest.fixture
def mock_message(session_id: uuid.UUID, now: datetime) -> Message:
    msg = MagicMock(spec=Message)
    msg.id = uuid.uuid4()
    msg.session_id = session_id
    msg.role = "assistant"
    msg.content = "Hello! How can I help?"
    msg.prompt_tokens = 20
    msg.completion_tokens = 10
    msg.cost = 0.000009
    msg.created_at = now
    return msg


@pytest_asyncio.fixture
async def client(mock_db: AsyncMock, mock_openai_service: AsyncMock) -> AsyncClient:
    async def override_get_session():
        yield mock_db

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_openai_service] = lambda: mock_openai_service

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
