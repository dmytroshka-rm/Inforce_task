from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from openai import APIError

from app.core.exceptions import OpenAIServiceError
from app.services.openai_service import OpenAIService


@pytest.fixture
def mock_openai_response() -> MagicMock:
    usage = MagicMock()
    usage.prompt_tokens = 50
    usage.completion_tokens = 100

    message = MagicMock()
    message.content = "Hello! How can I help you?"

    choice = MagicMock()
    choice.message = message

    response = MagicMock()
    response.choices = [choice]
    response.usage = usage
    return response


class TestOpenAIService:
    @pytest.mark.asyncio
    async def test_chat_returns_response(self, mock_openai_response: MagicMock) -> None:
        with patch.object(OpenAIService, "__init__", lambda self: None):
            service = OpenAIService()
            service._client = MagicMock()
            service._client.chat.completions.create = AsyncMock(return_value=mock_openai_response)

            result = await service.chat(
                messages=[{"role": "user", "content": "Hi"}],
                model="gpt-4o-mini",
            )

            assert result.content == "Hello! How can I help you?"
            assert result.prompt_tokens == 50
            assert result.completion_tokens == 100

    @pytest.mark.asyncio
    async def test_chat_passes_messages_and_model(self, mock_openai_response: MagicMock) -> None:
        with patch.object(OpenAIService, "__init__", lambda self: None):
            service = OpenAIService()
            service._client = MagicMock()
            service._client.chat.completions.create = AsyncMock(return_value=mock_openai_response)

            messages = [
                {"role": "user", "content": "Hello"},
                {"role": "assistant", "content": "Hi there!"},
                {"role": "user", "content": "How are you?"},
            ]
            await service.chat(messages=messages, model="gpt-5")

            service._client.chat.completions.create.assert_called_once_with(
                model="gpt-5",
                messages=messages,
            )

    @pytest.mark.asyncio
    async def test_chat_handles_none_content(self, mock_openai_response: MagicMock) -> None:
        mock_openai_response.choices[0].message.content = None

        with patch.object(OpenAIService, "__init__", lambda self: None):
            service = OpenAIService()
            service._client = MagicMock()
            service._client.chat.completions.create = AsyncMock(return_value=mock_openai_response)

            result = await service.chat(
                messages=[{"role": "user", "content": "Hi"}],
                model="gpt-4o-mini",
            )
            assert result.content == ""

    @pytest.mark.asyncio
    async def test_chat_handles_none_usage(self, mock_openai_response: MagicMock) -> None:
        mock_openai_response.usage = None

        with patch.object(OpenAIService, "__init__", lambda self: None):
            service = OpenAIService()
            service._client = MagicMock()
            service._client.chat.completions.create = AsyncMock(return_value=mock_openai_response)

            result = await service.chat(
                messages=[{"role": "user", "content": "Hi"}],
                model="gpt-4o-mini",
            )
            assert result.prompt_tokens == 0
            assert result.completion_tokens == 0

    @pytest.mark.asyncio
    async def test_chat_raises_openai_service_error_on_api_error(self) -> None:
        with patch.object(OpenAIService, "__init__", lambda self: None):
            service = OpenAIService()
            service._client = MagicMock()

            api_error = APIError(
                message="Rate limit exceeded",
                request=MagicMock(),
                body=None,
            )
            service._client.chat.completions.create = AsyncMock(side_effect=api_error)

            with pytest.raises(OpenAIServiceError):
                await service.chat(
                    messages=[{"role": "user", "content": "Hi"}],
                    model="gpt-4o-mini",
                )
