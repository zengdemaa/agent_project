from app.core.exceptions import AppException, ErrorCode
from app.core.logging import get_logger

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from app.langchain_models.model_factory import LangChainModelFactory
from app.langchain_tools.executor import (
    LangChainToolExecutionError,
    langchain_tool_executor,
)
from app.langchain_tools.registry import langchain_tool_registry

logger = get_logger(__name__)


# ====================== 通用工具调用循环（可复用） ======================
async def run_tool_calling_loop(
    messages: list[BaseMessage],
    model_with_tools,
    max_round: int = 5,
) -> tuple[str, list[dict], list[dict]]:
    """
    通用多轮工具调用循环
    :param messages: 初始消息列表
    :param model_with_tools: bind_tools 之后的模型
    :param max_round: 最大工具轮次，防止死循环
    :return: final_answer, all_tool_calls, serialized_tool_messages
    """
    all_tool_calls = []
    all_tool_messages = []

    for _ in range(max_round):
        try:
            resp = await model_with_tools.ainvoke(messages)
        except Exception as exc:
            logger.exception("tool_loop_model_call_failed")
            raise AppException(
                message="模型调用失败",
                code=ErrorCode.LLM_CALL_FAILED,
                status_code=500,
                data={"error": repr(exc)},
            ) from exc

        if not resp.tool_calls:
            # 没有工具调用，直接结束
            return resp.content, all_tool_calls, all_tool_messages

        all_tool_calls.extend(resp.tool_calls)

        # 执行工具
        try:
            tool_msg_list = await langchain_tool_executor.execute_tool_calls(resp.tool_calls)
        except LangChainToolExecutionError as exc:
            logger.exception(f"tool_loop_execute_error tool={exc.tool_name}")
            raise AppException(
                message=exc.message,
                code=ErrorCode.INTERNAL_ERROR,
                status_code=500,
                data={
                    "tool_name": exc.tool_name,
                    "detail": exc.detail,
                },
            ) from exc

        # 追加 AIMessage + ToolMessage，继续下一轮
        messages.append(resp)
        messages.extend(tool_msg_list)

        # 序列化保存，用于返回给上层
        for m in tool_msg_list:
            all_tool_messages.append({
                "tool_call_id": m.tool_call_id,
                "name": m.name,
                "content": m.content,
            })

    # 达到最大轮次，强制结束
    logger.warning("tool_loop reach max round limit")
    return resp.content, all_tool_calls, all_tool_messages


# ====================== 场景配置（抽离，方便新增其他场景） ======================
ECOMMERCE_CUSTOMER_SCENE = {
    "system_prompt": (
        "你是一个跨境电商客服助手。\n"
        "当用户询问订单、物流、发货状态时，优先调用工具查询真实信息。\n"
        "不要编造订单状态、物流公司或物流单号。\n"
        "如果用户没有提供订单号，应先追问订单号，不要调用 query_order。\n"
        "工具返回结果后，请用礼貌、简洁的中文回复用户。"
    ),
    "tool_names": ["query_order", "query_logistics", "transfer_human"],
}


# ====================== 业务 Service 薄壳 ======================
class LangChainToolCallingService:
    async def run_ecommerce_customer_service(
        self,
        user_question: str,
        provider: str = "deepseek",
        model_name: str = "deepseek-chat",
    ) -> dict:
        # 1. 构建模型 + 绑定工具
        model = LangChainModelFactory.create(
            provider=provider,
            model=model_name,
            temperature=0,
        )
        tools = langchain_tool_registry.get_many(ECOMMERCE_CUSTOMER_SCENE["tool_names"])
        model_with_tools = model.bind_tools(tools)

        # 2. 组装初始消息
        messages = [
            SystemMessage(content=ECOMMERCE_CUSTOMER_SCENE["system_prompt"]),
            HumanMessage(content=user_question),
        ]

        logger.info(f"ecommerce_customer_start model={model_name}")

        # 3. 交给通用循环跑多轮工具调用
        answer, tool_calls, tool_messages = await run_tool_calling_loop(
            messages=messages,
            model_with_tools=model_with_tools,
            max_round=5,
        )

        used_tools = len(tool_calls) > 0
        logger.info(
            f"ecommerce_customer_success model={model_name} "
            f"tool_count={len(tool_calls)}"
        )

        return {
            "answer": answer,
            "tool_calls": tool_calls,
            "tool_messages": tool_messages,
            "metadata": {
                "used_tools": used_tools,
                "provider": provider,
                "model": model_name,
            },
        }


langchain_tool_calling_service = LangChainToolCallingService()
