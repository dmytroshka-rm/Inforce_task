import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.chat_session import ChatSession


class SessionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, title: str, model_name: str) -> ChatSession:
        session = ChatSession(title=title, model_name=model_name)
        self._db.add(session)
        await self._db.commit()
        await self._db.refresh(session)
        return session

    async def get_by_id(self, session_id: uuid.UUID) -> ChatSession | None:
        query = (
            select(ChatSession)
            .where(ChatSession.id == session_id)
            .options(selectinload(ChatSession.messages))
        )
        result = await self._db.execute(query)
        return result.scalar_one_or_none()

    async def get_all(self) -> list[ChatSession]:
        query = (
            select(ChatSession)
            .options(selectinload(ChatSession.messages))
            .order_by(ChatSession.updated_at.desc())
        )
        result = await self._db.execute(query)
        return list(result.scalars().all())

    async def delete(self, session_id: uuid.UUID) -> bool:
        session = await self.get_by_id(session_id)
        if session is None:
            return False
        await self._db.delete(session)
        await self._db.commit()
        return True
