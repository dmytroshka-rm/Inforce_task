import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_session import ChatSession
from app.models.message import Message
from app.repositories.session_repository import SessionRepository
from app.repositories.message_repository import MessageRepository
from app.services.openai_service import OpenAIService
from app.services.cost_service import calculate_cost
from app.core.exceptions import SessionNotFoundError


class ChatService:
    def __init__(self, db: AsyncSession, openai_service: OpenAIService) -> None:
        self._db = db
        self._session_repo = SessionRepository(db)
        self._message_repo = MessageRepository(db)
        self._openai = openai_service

    async def create_session(self, title: str, model_name: str) -> ChatSession:
        session = await self._session_repo.create(title=title, model_name=model_name)
        await self._db.commit()
        return session

    async def get_all_sessions(self) -> list[dict]:
        sessions = await self._session_repo.get_all()
        stats = await self._message_repo.get_all_session_stats()
        return [
            {
                "session": s,
                "message_count": stats.get(s.id, {}).get("message_count", 0),
                "total_cost": stats.get(s.id, {}).get("total_cost", 0.0),
            }
            for s in sessions
        ]

    async def send_message(self, session_id: uuid.UUID, content: str) -> Message:
        session = await self._session_repo.get_by_id(session_id)
        if session is None:
            raise SessionNotFoundError(str(session_id))

        await self._message_repo.create(
            session_id=session_id,
            role="user",
            content=content,
        )

        history = await self._message_repo.get_by_session_id(session_id)
        messages = [{"role": msg.role, "content": msg.content} for msg in history]

        response = await self._openai.chat(messages=messages, model=session.model_name)

        cost = calculate_cost(
            model=session.model_name,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
        )

        assistant_msg = await self._message_repo.create(
            session_id=session_id,
            role="assistant",
            content=response.content,
            prompt_tokens=response.prompt_tokens,
            completion_tokens=response.completion_tokens,
            cost=cost,
        )

        await self._session_repo.touch(session_id)
        await self._db.commit()

        return assistant_msg

    async def get_history(self, session_id: uuid.UUID) -> dict:
        session = await self._session_repo.get_by_id(session_id)
        if session is None:
            raise SessionNotFoundError(str(session_id))

        messages = await self._message_repo.get_by_session_id(session_id)
        total_cost = await self._message_repo.get_session_total_cost(session_id)
        total_tokens = await self._message_repo.get_session_total_tokens(session_id)

        return {
            "session": session,
            "messages": messages,
            "total_cost": total_cost,
            "total_tokens": total_tokens,
        }

    async def delete_session(self, session_id: uuid.UUID) -> bool:
        deleted = await self._session_repo.delete(session_id)
        if not deleted:
            raise SessionNotFoundError(str(session_id))
        await self._db.commit()
        return True
