from dataclasses import dataclass

from openai import AsyncOpenAI

from app.core.config import settings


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
        response = await self._client.chat.completions.create(
            model=model or settings.OPENAI_MODEL,
            messages=messages,
        )

        choice = response.choices[0]
        usage = response.usage

        return OpenAIResponse(
            content=choice.message.content or "",
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
        )
