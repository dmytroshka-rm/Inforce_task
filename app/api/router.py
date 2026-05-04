import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.schemas.session import CreateSessionRequest, SessionResponse, SessionListResponse
from app.schemas.message import SendMessageRequest, MessageResponse, ChatHistoryResponse
from app.services.chat_service import ChatService
from app.services.openai_service import OpenAIService, get_openai_service

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


def get_chat_service(
    db: AsyncSession = Depends(get_session),
    openai_service: OpenAIService = Depends(get_openai_service),
) -> ChatService:
    return ChatService(db, openai_service)


@router.post("", response_model=SessionResponse, status_code=201)
async def create_session(
    body: CreateSessionRequest,
    service: ChatService = Depends(get_chat_service),
) -> SessionResponse:
    session = await service.create_session(
        title=body.title,
        model_name=body.model_name,
    )
    return SessionResponse(
        id=session.id,
        title=session.title,
        model_name=session.model_name,
        created_at=session.created_at,
        updated_at=session.updated_at,
        message_count=0,
        total_cost=0.0,
    )


@router.get("", response_model=SessionListResponse)
async def list_sessions(
    service: ChatService = Depends(get_chat_service),
) -> SessionListResponse:
    items = await service.get_all_sessions()
    return SessionListResponse(
        sessions=[
            SessionResponse(
                id=item["session"].id,
                title=item["session"].title,
                model_name=item["session"].model_name,
                created_at=item["session"].created_at,
                updated_at=item["session"].updated_at,
                message_count=item["message_count"],
                total_cost=item["total_cost"],
            )
            for item in items
        ]
    )


@router.post("/{session_id}/messages", response_model=MessageResponse, status_code=201)
async def send_message(
    session_id: uuid.UUID,
    body: SendMessageRequest,
    service: ChatService = Depends(get_chat_service),
) -> MessageResponse:
    message = await service.send_message(
        session_id=session_id,
        content=body.content,
    )
    return MessageResponse.model_validate(message)


@router.get("/{session_id}", response_model=ChatHistoryResponse)
async def get_session_history(
    session_id: uuid.UUID,
    service: ChatService = Depends(get_chat_service),
) -> ChatHistoryResponse:
    data = await service.get_history(session_id)
    session = data["session"]
    return ChatHistoryResponse(
        id=session.id,
        title=session.title,
        model_name=session.model_name,
        created_at=session.created_at,
        updated_at=session.updated_at,
        total_cost=data["total_cost"],
        total_tokens=data["total_tokens"],
        messages=[MessageResponse.model_validate(m) for m in data["messages"]],
    )


@router.delete("/{session_id}", status_code=204)
async def delete_session(
    session_id: uuid.UUID,
    service: ChatService = Depends(get_chat_service),
) -> None:
    await service.delete_session(session_id)
