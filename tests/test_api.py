import uuid
from unittest.mock import AsyncMock, patch

import pytest
from httpx import AsyncClient

from app.models.chat_session import ChatSession
from app.models.message import Message
from app.services.openai_service import OpenAIResponse


class TestCreateSession:
    @pytest.mark.asyncio
    async def test_create_session_success(
        self, client: AsyncClient, mock_chat_session: ChatSession
    ) -> None:
        with patch(
            "app.services.chat_service.SessionRepository.create",
            new_callable=AsyncMock,
            return_value=mock_chat_session,
        ):
            response = await client.post(
                "/api/sessions",
                json={"title": "Test Chat", "model_name": "gpt-4o-mini"},
            )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Chat"
        assert data["model_name"] == "gpt-4o-mini"
        assert data["message_count"] == 0
        assert data["total_cost"] == 0.0

    @pytest.mark.asyncio
    async def test_create_session_empty_title(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/sessions",
            json={"title": "", "model_name": "gpt-4o-mini"},
        )
        assert response.status_code == 422


class TestListSessions:
    @pytest.mark.asyncio
    async def test_list_sessions_empty(self, client: AsyncClient) -> None:
        with (
            patch(
                "app.services.chat_service.SessionRepository.get_all",
                new_callable=AsyncMock,
                return_value=[],
            ),
            patch(
                "app.services.chat_service.MessageRepository.get_all_session_stats",
                new_callable=AsyncMock,
                return_value={},
            ),
        ):
            response = await client.get("/api/sessions")

        assert response.status_code == 200
        data = response.json()
        assert data["sessions"] == []

    @pytest.mark.asyncio
    async def test_list_sessions_with_data(
        self, client: AsyncClient, mock_chat_session: ChatSession, session_id: uuid.UUID
    ) -> None:
        with (
            patch(
                "app.services.chat_service.SessionRepository.get_all",
                new_callable=AsyncMock,
                return_value=[mock_chat_session],
            ),
            patch(
                "app.services.chat_service.MessageRepository.get_all_session_stats",
                new_callable=AsyncMock,
                return_value={
                    session_id: {"message_count": 2, "total_cost": 0.001},
                },
            ),
        ):
            response = await client.get("/api/sessions")

        assert response.status_code == 200
        data = response.json()
        assert len(data["sessions"]) == 1
        assert data["sessions"][0]["title"] == "Test Chat"
        assert data["sessions"][0]["message_count"] == 2
        assert data["sessions"][0]["total_cost"] == 0.001


class TestSendMessage:
    @pytest.mark.asyncio
    async def test_send_message_success(
        self,
        client: AsyncClient,
        mock_chat_session: ChatSession,
        mock_message: Message,
        mock_openai_service: AsyncMock,
        session_id: uuid.UUID,
    ) -> None:
        mock_openai_service.chat.return_value = OpenAIResponse(
            content="Hello!", prompt_tokens=20, completion_tokens=10
        )
        with (
            patch(
                "app.services.chat_service.SessionRepository.get_by_id",
                new_callable=AsyncMock,
                return_value=mock_chat_session,
            ),
            patch(
                "app.services.chat_service.MessageRepository.create",
                new_callable=AsyncMock,
                return_value=mock_message,
            ),
            patch(
                "app.services.chat_service.MessageRepository.get_by_session_id",
                new_callable=AsyncMock,
                return_value=[],
            ),
            patch(
                "app.services.chat_service.SessionRepository.touch",
                new_callable=AsyncMock,
            ),
        ):
            response = await client.post(
                f"/api/sessions/{session_id}/messages",
                json={"content": "Hi there"},
            )

        assert response.status_code == 201
        data = response.json()
        assert data["role"] == "assistant"
        assert data["prompt_tokens"] == 20
        assert data["completion_tokens"] == 10

    @pytest.mark.asyncio
    async def test_send_message_empty_content(
        self, client: AsyncClient, session_id: uuid.UUID
    ) -> None:
        response = await client.post(
            f"/api/sessions/{session_id}/messages",
            json={"content": ""},
        )
        assert response.status_code == 422


class TestGetSessionHistory:
    @pytest.mark.asyncio
    async def test_get_history_success(
        self,
        client: AsyncClient,
        mock_chat_session: ChatSession,
        session_id: uuid.UUID,
    ) -> None:
        with (
            patch(
                "app.services.chat_service.SessionRepository.get_by_id",
                new_callable=AsyncMock,
                return_value=mock_chat_session,
            ),
            patch(
                "app.services.chat_service.MessageRepository.get_by_session_id",
                new_callable=AsyncMock,
                return_value=[],
            ),
            patch(
                "app.services.chat_service.MessageRepository.get_session_total_cost",
                new_callable=AsyncMock,
                return_value=0.005,
            ),
            patch(
                "app.services.chat_service.MessageRepository.get_session_total_tokens",
                new_callable=AsyncMock,
                return_value=150,
            ),
        ):
            response = await client.get(f"/api/sessions/{session_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Test Chat"
        assert data["total_cost"] == 0.005
        assert data["total_tokens"] == 150
        assert data["messages"] == []

    @pytest.mark.asyncio
    async def test_get_history_not_found(
        self, client: AsyncClient, session_id: uuid.UUID
    ) -> None:
        with patch(
            "app.services.chat_service.SessionRepository.get_by_id",
            new_callable=AsyncMock,
            return_value=None,
        ):
            response = await client.get(f"/api/sessions/{session_id}")

        assert response.status_code == 404


class TestDeleteSession:
    @pytest.mark.asyncio
    async def test_delete_session_success(
        self,
        client: AsyncClient,
        mock_chat_session: ChatSession,
        session_id: uuid.UUID,
    ) -> None:
        with patch(
            "app.services.chat_service.SessionRepository.delete",
            new_callable=AsyncMock,
            return_value=True,
        ):
            response = await client.delete(f"/api/sessions/{session_id}")

        assert response.status_code == 204

    @pytest.mark.asyncio
    async def test_delete_session_not_found(
        self, client: AsyncClient, session_id: uuid.UUID
    ) -> None:
        with patch(
            "app.services.chat_service.SessionRepository.delete",
            new_callable=AsyncMock,
            return_value=False,
        ):
            response = await client.delete(f"/api/sessions/{session_id}")

        assert response.status_code == 404
