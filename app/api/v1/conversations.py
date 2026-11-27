from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession
from redis import Redis

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db_session
from app.dependencies.pagination import PaginationParams
from app.schemas.conversation import (
    ConversationCreateRequest,
    ConversationMessagesResponse,
    ConversationResponse,
)
from app.schemas.response import ApiResponse
from app.schemas.user import CurrentUser
from app.service.conversation_service import (
    create_conversation,
    get_conversation_messages,
    get_conversation_by_id,
    list_conversation,
)
from app.dependencies.redis import get_redis_client

router = APIRouter()


@router.post("/conversations", response_model=ApiResponse[ConversationResponse])
async def create_new_conversation(
    request: ConversationCreateRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[ConversationResponse]:
    result = await create_conversation(
        db=db,
        request=request,
        user_id=current_user.user_id,
    )

    return ApiResponse[ConversationResponse](
        data=result
    )


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=ApiResponse[ConversationMessagesResponse],
)
async def get_messages(
    conversation_id: str = Path(..., description="会话 ID"),
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis_client),
) -> ApiResponse[ConversationMessagesResponse]:
    result = await get_conversation_messages(
        db=db,
        conversation_id=conversation_id,
        redis=redis,
    )

    return ApiResponse[ConversationMessagesResponse](
        data=result
    )

@router.get("/conversations", response_model=ApiResponse[dict])
async def list_conversations(
    pagination: PaginationParams = Depends(PaginationParams),
    db: AsyncSession = Depends(get_db_session),
) -> ApiResponse[dict]:
    items = await list_conversation(
        db=db,
        offset=pagination.offset,
        limit=pagination.page_size
    )
    return ApiResponse[dict](
        data={
            "page": pagination.page,
            "page_size": pagination.page_size,
            "offset": pagination.offset,
            "items": items,
        }
    )

@router.get("/conversations/{conversation_id}", response_model=ApiResponse[ConversationResponse])
async def get_single_conversation(
    conversation_id: str = Path(...),
    db: AsyncSession = Depends(get_db_session),
):
    conv = await get_conversation_by_id(db, conversation_id)
    return ApiResponse[ConversationResponse](data=conv)
