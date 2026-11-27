from fastapi import APIRouter, Path, Query, Body, Depends, Request
from fastapi.responses import StreamingResponse

from redis.asyncio import Redis

from app.schemas.response import ApiResponse
from app.dependencies.auth import get_current_user
from app.schemas.user import CurrentUser
from app.core.request_context import get_trace_id

from app.schemas.chat import ChatRequest, ChatResponse, GenerateTitleRequest, GenerateTitleResponse
from app.service.chat_service import chat_with_ai
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependencies.database import get_db_session
from app.dependencies.redis import get_redis_client
from app.dependencies.rate_limit import chat_rate_limit
from app.llm.base import BaseLLMProvider
from app.dependencies.llm import get_llm_provider

from app.service.chat_stream_service import stream_chat_with_ai


router = APIRouter()


# 这个接口返回 ApiResponse
# data 里面是 ChatResponse
@router.post(
    "/chat",
    response_model=ApiResponse[ChatResponse],
    dependencies=[Depends(chat_rate_limit)]
)
async def chat(
    request: ChatRequest,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis_client),
    llm_provider: BaseLLMProvider = Depends(get_llm_provider),
) -> ApiResponse[ChatResponse]:
    result = await chat_with_ai(
        request,
        db,
        redis,
        llm_provider
    )
    result.trace_id = f"{result.trace_id}_user_{current_user.user_id}"

    return ApiResponse[ChatResponse](
        data=result.model_dump()
    )

@router.post(
    "/chat/stream",
    dependencies=[Depends(chat_rate_limit)],
)
async def chat_stream(
    request: ChatRequest,
    http_request: Request,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db_session),
    redis: Redis = Depends(get_redis_client),
    llm_provider: BaseLLMProvider = Depends(get_llm_provider),
):
    async def event_generator():
        async for event in stream_chat_with_ai(
            request=request,
            llm_provider=llm_provider,
            db=db,
            redis=redis,
        ):
            # 判断客户端是否断开连接
            if await http_request.is_disconnected():
                break

            yield event

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

@router.post("/conversations/{conversation_id}/chat", response_model=ApiResponse[ChatResponse])
async def chat_in_conversation(
    request: ChatRequest,
    # Path表示该参数从请求路径中拿例如/api/v1/conversations/1001/chat?debug=false中的"1001"
    conversation_id: str = Path(..., description="会话 ID"),
    # query参数
    debug: bool = Query(default=False, description="是否开启调试模式"),
) -> ApiResponse[ChatResponse]:
    result = await chat_with_ai(request,)

    if debug:
        result.trace_id = result.trace_id or "debug_trace"

    result.session_id = conversation_id

    return ApiResponse[ChatResponse](
        data=result
    )

@router.post("/chat/title", response_model=ApiResponse[GenerateTitleResponse])
async def generate_chat_title(
    request: GenerateTitleRequest,
) -> ApiResponse[GenerateTitleResponse]:
    title = request.message[:20]

    return ApiResponse[GenerateTitleResponse](
        data=GenerateTitleResponse(title=title)
    )

# @router.post("/chat/di-demo", response_model=ApiResponse[ChatResponse])
# async def chat_di_demo(
#     request: ChatRequest,
#     current_user: CurrentUser = Depends(get_current_user),
#     llm_provider: BaseLLMProvider = Depends(get_llm_provider),
# ) -> ApiResponse[ChatResponse]:
#     latest_message = request.messages[-1].content
#
#     answer = await llm_provider.chat(
#         message=f"用户 {current_user.username} 问：{latest_message}"
#     )
#
#     result = ChatResponse(
#         answer=answer,
#         model=llm_provider.model,
#         session_id=request.session_id,
#     )
#
#     return ApiResponse[ChatResponse](
#         data=result,
#         trace_id=get_trace_id(),
#     )