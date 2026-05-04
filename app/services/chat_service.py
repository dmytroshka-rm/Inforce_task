import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_session import ChatSession
from app.repositories.session_repository import SessionRepository
from app.repositories.message_repository import MessageRepository


class ChatService:
    def __init__(self, db: AsyncSession) -> None:
        self._session_repo = SessionRepository(db)
        self._message_repo = MessageRepository(db)

    async def create_session(self, title: str, model_name: str) -> ChatSession:
        return await self._session_repo.create(title=title, model_name=model_name)
