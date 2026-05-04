from dataclasses import dataclass

from openai import AsyncOpenAI, APIError

from app.core.config import settings
from app.core.exceptions import OpenAIServiceError


@dataclass
class OpenAIResponse:
    content: str
    prompt_tokens: int
    completion_tokens: int


class OpenAIService:
    def __init__(self) -> None:
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def chat(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
    ) -> OpenAIResponse:
        try:
            response = await self._client.chat.completions.create(
                model=model or settings.OPENAI_MODEL,
                messages=messages,
            )
        except APIError as e:
            raise OpenAIServiceError(str(e)) from e

        choice = response.choices[0]
        usage = response.usage

        return OpenAIResponse(
            content=choice.message.content or "",
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
        )


_openai_service: OpenAIService | None = None


def get_openai_service() -> OpenAIService:
    global _openai_service
    if _openai_service is None:
        _openai_service = OpenAIService()
    return _openai_service
