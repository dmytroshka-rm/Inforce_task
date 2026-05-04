import uuid

from sqlalchemy import select, update, delete as sa_delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_session import ChatSession


class SessionRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, title: str, model_name: str) -> ChatSession:
        session = ChatSession(title=title, model_name=model_name)
        self._db.add(session)
        await self._db.flush()
        await self._db.refresh(session)
        return session

    async def get_by_id(self, session_id: uuid.UUID) -> ChatSession | None:
        query = select(ChatSession).where(ChatSession.id == session_id)
        result = await self._db.execute(query)
        return result.scalar_one_or_none()

    async def get_all(self) -> list[ChatSession]:
        query = select(ChatSession).order_by(ChatSession.updated_at.desc())
        result = await self._db.execute(query)
        return list(result.scalars().all())

    async def touch(self, session_id: uuid.UUID) -> None:
        query = (
            update(ChatSession)
            .where(ChatSession.id == session_id)
            .values(updated_at=func.now())
        )
        await self._db.execute(query)

    async def delete(self, session_id: uuid.UUID) -> bool:
        query = sa_delete(ChatSession).where(ChatSession.id == session_id)
        result = await self._db.execute(query)
        return result.rowcount > 0
