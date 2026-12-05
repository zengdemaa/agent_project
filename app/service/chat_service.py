import asyncio
import uuid
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import AppException, ErrorCode
from app.repositories.conversation_repository import conversation_repository
from app.llm.base import BaseLLMProvider
from app.llm.errors import LLMProviderError
from app.llm.factory import LLMProviderFactory
from app.llm.schemas import LLMMessage, LLMRequest, LLMRole
from app.prompts.base import PromptScenario
from app.service.prompt_service import prompt_service
from app.structured_outputs.schemas import IntentClassificationOutput
from app.service.structured_output_service import structured_output_service
from app.langchain_agents.service import langchain_agent_service
from app.langchain_rag.service import langchain_rag_service
from app.langchain_agent_rag.service import langchain_agent_rag_service
from app.redis.cache import (
    cache_chat_response,
    get_cached_chat_response,
)
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    MessageRole,
    SourceDocument,
    TokenUsage,
)


logger = get_logger(__name__)

_ASK_ORDER_ID_REPLY = "请提供订单号，我来帮你查询订单状态。"
_TRANSFER_HUMAN_REPLY = "正在为你转接人工客服，请稍候……"
_INTENT_FALLBACK_NOTICE = "（意图识别暂不可用，已按普通对话处理）"

async def chat_with_ai(
    request: ChatRequest,
    db: AsyncSession | None = None,
    redis: Redis | None = None,
    llm_provider: BaseLLMProvider | None = None,
) -> ChatResponse:
    latest_user_message = get_latest_user_message(request)
    model = request.model or settings.default_model

    if redis:
        cached_answer = await get_cached_chat_response(
            redis=redis,
            question=latest_user_message,
        )

        if cached_answer:
            logger.info("chat_response_cache_hit")

            return ChatResponse(
                answer=cached_answer,
                model=model,
                session_id=request.session_id,
                message_id=f"m_{uuid.uuid4().hex[:8]}",
                usage=TokenUsage(),
                sources=[],
                trace_id=f"trace_{uuid.uuid4().hex[:8]}",
            )
    # 电商agent场景
    if request.prompt_scenario == "ecommerce_customer_service":
        agent_rag_result = await langchain_agent_rag_service.run_ecommerce_agent_rag(
            user_question=latest_user_message,
            model_name=model,
            provider="deepseek",
        )

        return ChatResponse(
            answer=agent_rag_result.answer,
            model=model,
            session_id=request.session_id,
            message_id=f"m_{uuid.uuid4().hex[:8]}",
            usage=TokenUsage(),
            sources=[
                SourceDocument(
                    document_id=source.document_id or "",
                    title=source.source or "",
                    content=source.content_preview,
                    score=0,
                    metadata={
                        "chunk_id": source.chunk_id,
                        "source": source.source,
                    },
                )
                for source in agent_rag_result.sources
            ],
            trace_id=f"trace_{uuid.uuid4().hex[:8]}",
            metadata={
                "agent_rag": True,
                "used_tools": agent_rag_result.used_tools,
                "used_rag": agent_rag_result.used_rag,
                "tool_calls": agent_rag_result.tool_calls,
                "agent_messages": [
                    item.model_dump()
                    for item in agent_rag_result.messages
                ],
            },
        )
    # rag知识库问答场景
    if request.prompt_scenario == "rag_qa":
        rag_result = langchain_rag_service.ask(
            question=latest_user_message,
            provider="deepseek",
            model_name=model,
            k=4,
        )

        return ChatResponse(
            answer=rag_result.answer,
            model=model,
            session_id=request.session_id,
            message_id=f"m_{uuid.uuid4().hex[:8]}",
            usage=TokenUsage(),
            sources=[
                SourceDocument(
                    document_id=source.document_id or "",
                    title=source.source or "",
                    content=source.content_preview,
                    score=0,
                    metadata={
                        "chunk_id": source.chunk_id,
                        "source": source.source,
                    },
                )
                for source in rag_result.sources
            ],
            trace_id=f"trace_{uuid.uuid4().hex[:8]}",
            metadata={
                "rag": True,
                "source_count": len(rag_result.sources),
            },
        )
    # ===== 新增：意图识别 + 早退 =====
    early_response = await resolve_intent_early_return(
        request=request,
        model=model,
        latest_user_message=latest_user_message,
        llm_provider=llm_provider,
    )
    if early_response is not None:
        await persist_early_return_messages(
            db=db,
            request=request,
            model=model,
            latest_user_message=latest_user_message,
            answer=early_response.answer,
        )
        return early_response
    # ===== 新增结束 =====
    llm_request = build_llm_request_from_chat_request(request)

    try:
        llm_response = await llm_provider.chat(llm_request)
    except LLMProviderError as exc:
        logger.exception(
            f"chat_llm_provider_error provider={exc.provider} "
            f"status_code={exc.status_code}"
        )
        raise AppException(
            message=exc.message,
            code=ErrorCode.LLM_CALL_FAILED,
            status_code=500,
            data={
                "provider": exc.provider,
                "status_code": exc.status_code,
            },
        ) from exc

    answer = llm_response.content

    usage = TokenUsage(
        prompt_tokens=llm_response.usage.prompt_tokens,
        completion_tokens=llm_response.usage.completion_tokens,
        total_tokens=llm_response.usage.total_tokens,
    )

    if redis:
        await cache_chat_response(
            redis=redis,
            question=latest_user_message,
            answer=answer,
        )

    if db and request.session_id:
        await conversation_repository.add_message(
            db=db,
            conversation_id=request.session_id,
            role=MessageRole.USER.value,
            content=latest_user_message,
            model=model,
            prompt_tokens=usage.prompt_tokens,
        )

        await conversation_repository.add_message(
            db=db,
            conversation_id=request.session_id,
            role=MessageRole.ASSISTANT.value,
            content=answer,
            model=model,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens
        )
    logger.info(
        f"chat_success model={model} answer_length={len(answer)} "
        f"total_tokens={usage.total_tokens}"
    )
    return ChatResponse(
        answer=answer,
        model=model,
        session_id=request.session_id or f"s_{uuid.uuid4().hex[:8]}",
        message_id=f"m_{uuid.uuid4().hex[:8]}",
        usage=usage,
        sources=build_mock_sources(latest_user_message),
        trace_id=f"trace_{uuid.uuid4().hex[:8]}",
    )

# 获取用户最后一条消息,最后一条 user 消息作为当前问题
def get_latest_user_message(request: ChatRequest) -> str:
    for message in reversed(request.messages):
        if message.role == MessageRole.USER:
            return message.content

    return request.messages[-1].content

# 构建模型请求参数转换
def build_llm_request_from_chat_request(request: ChatRequest) -> LLMRequest:
    return LLMRequest(
        model=request.model,
        messages=build_prompt_messages_for_chat(request),
        temperature=request.temperature,
        stream=request.stream,
    )

# RAG 来源
def build_mock_sources(question: str) -> list[SourceDocument]:
    if "RAG" not in question and "知识库" not in question:
        return []

    return [
        SourceDocument(
            document_id="doc_001",
            title="企业知识库说明文档",
            content="RAG 是 Retrieval Augmented Generation，用于结合外部知识增强大模型回答。",
            score=0.89,
            metadata={
                "source": "mock",
                "page": 1,
            },
        )
    ]

def build_prompt_messages_for_chat(request: ChatRequest) -> list[LLMMessage]:
    version = request.prompt_version or "v1"
    has_system_message = any(
        message.role == MessageRole.SYSTEM
        for message in request.messages
    )

    if has_system_message:
        return [
            LLMMessage(
                role=LLMRole(message.role.value),
                content=message.content,
            )
            for message in request.messages
        ]

    latest_user_message = get_latest_user_message(request)

    if request.prompt_scenario == PromptScenario.ECOMMERCE_CUSTOMER_SERVICE.value:
        return prompt_service.render_by_scenario(
            scenario=PromptScenario.ECOMMERCE_CUSTOMER_SERVICE,
            version=version,
            variables={
                "user_question": latest_user_message,
                "business_rules": request.metadata.get(
                    "business_rules",
                    "暂无额外业务规则。",
                ),
                "order_info": request.metadata.get(
                    "order_info",
                    "用户未提供订单信息。",
                ),
            },
        )

    return prompt_service.render_by_scenario(
        scenario=PromptScenario.GENERAL_CHAT,
        variables={
            "user_question": latest_user_message,
        },
    )


async def resolve_intent_early_return(
    request: ChatRequest,
    model: str,
    latest_user_message: str,
    llm_provider: BaseLLMProvider,
) -> ChatResponse | None:
    """
    调意图识别。命中早退规则则返回 ChatResponse；否则返回 None 表示继续普通聊天。
    意图识别本身失败时降级：返回 None，并由调用方追加降级提示（见 chat_with_ai）。
    这里不吞异常，用返回值区分，调用方决定降级提示怎么拼。
    """
    try:
        intent_result: IntentClassificationOutput = (
            await structured_output_service.classify_intent(
                user_question=latest_user_message,
                model=model,
                llm_provider=llm_provider,
            )
        )
    except AppException as exc:
        # 意图识别失败：记日志，返回 None + 标记降级
        logger.warning(
            f"intent_classification_failed code={exc.code} "
            f"message={exc.message} fallback=normal_chat"
        )
        return None

    logger.info(
        f"intent_classified intent={intent_result.intent} "
        f"need_order_id={intent_result.need_order_id} "
        f"reply_strategy={intent_result.reply_strategy} "
        f"confidence={intent_result.confidence}"
    )

    if intent_result.intent == "query_order" and intent_result.need_order_id:
        return build_early_return_response(
            request=request,
            model=model,
            answer=_ASK_ORDER_ID_REPLY,
        )

    if intent_result.intent == "human_service":
        return build_early_return_response(
            request=request,
            model=model,
            answer=_TRANSFER_HUMAN_REPLY,
        )

    return None


def build_early_return_response(
    request: ChatRequest,
    model: str,
    answer: str,
) -> ChatResponse:
    """构造早退 ChatResponse（不调用 LLM，usage 为 0）"""
    return ChatResponse(
        answer=answer,
        model=model,
        session_id=request.session_id or f"s_{uuid.uuid4().hex[:8]}",
        message_id=f"m_{uuid.uuid4().hex[:8]}",
        usage=TokenUsage(),
        sources=[],
        trace_id=f"trace_{uuid.uuid4().hex[:8]}",
    )


async def persist_early_return_messages(
    db: AsyncSession | None,
    request: ChatRequest,
    model: str,
    latest_user_message: str,
    answer: str,
) -> None:
    """早退分支落库：记录 user 消息 + assistant 固定回复"""
    if not db or not request.session_id:
        return
    await conversation_repository.add_message(
        db=db,
        conversation_id=request.session_id,
        role=MessageRole.USER.value,
        content=latest_user_message,
        model=model,
        prompt_tokens=0,
    )
    await conversation_repository.add_message(
        db=db,
        conversation_id=request.session_id,
        role=MessageRole.ASSISTANT.value,
        content=answer,
        model=model,
        prompt_tokens=0,
        completion_tokens=0,
        total_tokens=0,
    )