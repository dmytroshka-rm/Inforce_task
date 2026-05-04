import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message


class MessageRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(
        self,
        session_id: uuid.UUID,
        role: str,
        content: str,
        prompt_tokens: int | None = None,
        completion_tokens: int | None = None,
        cost: float | None = None,
    ) -> Message:
        message = Message(
            session_id=session_id,
            role=role,
            content=content,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            cost=cost,
        )
        self._db.add(message)
        await self._db.flush()
        await self._db.refresh(message)
        return message

    async def get_by_session_id(self, session_id: uuid.UUID) -> list[Message]:
        query = (
            select(Message)
            .where(Message.session_id == session_id)
            .order_by(Message.created_at.asc())
        )
        result = await self._db.execute(query)
        return list(result.scalars().all())

    async def get_session_total_cost(self, session_id: uuid.UUID) -> float:
        query = select(func.coalesce(func.sum(Message.cost), 0.0)).where(
            Message.session_id == session_id
        )
        result = await self._db.execute(query)
        return float(result.scalar_one())

    async def get_all_session_stats(self) -> dict[uuid.UUID, dict]:
        query = (
            select(
                Message.session_id,
                func.count(Message.id).label("message_count"),
                func.coalesce(func.sum(Message.cost), 0.0).label("total_cost"),
            )
            .group_by(Message.session_id)
        )
        result = await self._db.execute(query)
        return {
            row.session_id: {
                "message_count": row.message_count,
                "total_cost": float(row.total_cost),
            }
            for row in result.all()
        }

    async def get_session_total_tokens(self, session_id: uuid.UUID) -> int:
        query = select(
            func.coalesce(func.sum(Message.prompt_tokens), 0)
            + func.coalesce(func.sum(Message.completion_tokens), 0)
        ).where(Message.session_id == session_id)
        result = await self._db.execute(query)
        return int(result.scalar_one())
