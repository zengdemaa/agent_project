from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import AppException, ErrorCode
from redis.asyncio import Redis

from app.repositories.conversation_repository import conversation_repository
from app.schemas.conversation import (
    ConversationCreateRequest,
    ConversationMessagesResponse,
    ConversationResponse,
)

from app.redis.cache import (
    cache_recent_messages,
    get_cached_recent_messages,
)

# 创建会话
async def create_conversation(
    db: AsyncSession,
    request: ConversationCreateRequest,
    user_id: str | None = None,
) -> ConversationResponse:
    conversation = await conversation_repository.create(
        db=db,
        request=request,
        user_id=user_id,
    )

    return ConversationResponse(
        conversation_id=conversation.id,
        title=conversation.title,
        status=conversation.status,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )

# 根据会话id获取对应的会话消息
async def get_conversation_messages(
    db: AsyncSession,
    conversation_id: str,
    redis: Redis,
) -> ConversationMessagesResponse:
    # 先查 Redis
    #  ↓
    # Redis 命中，直接返回
    #  ↓
    # Redis 没命中，查 PostgreSQL
    #  ↓
    # 把最近消息写入 Redis
    #  ↓
    # 返回结果
    if redis:
        cached_messages = await get_cached_recent_messages(
            redis=redis,
            conversation_id=conversation_id,
        )
        if cached_messages is not None:
            return ConversationMessagesResponse(
                conversation_id=conversation_id,
                messages=cached_messages,
            )

    messages = await conversation_repository.get_messages(
        db=db,
        conversation_id=conversation_id,
    )
    if redis:
        await cache_recent_messages(
            redis=redis,
            conversation_id=conversation_id,
            messages=messages[-10:],
        )

    return ConversationMessagesResponse(
        conversation_id=conversation_id,
        messages=messages,
    )

# 查询对应conversation_id的会话
async def get_conversation_by_id(
    db: AsyncSession,
    conversation_id: str
) -> ConversationResponse:
    conv = await conversation_repository.get_by_id(db, conversation_id)
    if not conv:
        raise AppException(
            message="会话不存在",
            code=ErrorCode.CONVERSATION_NOT_FOUND,
            status_code=404
        )
    return ConversationResponse(
        conversation_id=conv.id,
        title=conv.title,
        status=conv.status,
        created_at=conv.created_at,
        updated_at=conv.updated_at,
    )

#   查询该用户对话列表
async def list_conversation(
    db: AsyncSession,
    offset: int,
    limit: int
) -> list[ConversationResponse]:
    conv_list = await conversation_repository.list_conversations(db, offset=offset, limit=limit)
    resp_list = []
    for conv in conv_list:
        resp_list.append(ConversationResponse(
            conversation_id=conv.id,
            title=conv.title,
            status=conv.status,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
        ))
    return resp_list