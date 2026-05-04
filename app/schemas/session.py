import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    model_name: str = Field(default="gpt-4o-mini", max_length=50)


class SessionResponse(BaseModel):
    id: uuid.UUID
    title: str
    model_name: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    total_cost: float = 0.0

    model_config = {"from_attributes": True}


class SessionListResponse(BaseModel):
    sessions: list[SessionResponse]
