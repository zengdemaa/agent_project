from pydantic import BaseModel

from app.core.exceptions import AppException, ErrorCode
from app.core.config import settings
from app.llm.base import BaseLLMProvider
from app.llm.schemas import LLMMessage, LLMRequest, LLMRole
from app.structured_outputs.parser import (
    StructuredOutputParseError,
    parse_structured_output,
)

from app.structured_outputs.response_format import (
    build_json_object_response_format,
)


async def parse_or_repair_structured_output(
    raw_text: str,
    schema: type[BaseModel],
    model: str,
    llm_provider: BaseLLMProvider,
):
    """
    尝试解析 LLM 结构化输出。失败则让 LLM 修复，最多重试 settings.structured_output_max_retries 次。
    全部失败抛 AppException。
    """
    max_retries = max(0, settings.structured_output_max_retries)
    current_text = raw_text
    last_error: StructuredOutputParseError | None = None

    # 第 0 次：直接解析原始输出
    try:
        return parse_structured_output(raw_text=current_text, schema=schema)
    except StructuredOutputParseError as e:
        last_error = e

    # 循环重试：每次修复上一次的文本，再解析
    for attempt in range(1, max_retries + 1):
        repair_messages = [
            LLMMessage(
                role=LLMRole.SYSTEM,
                content=(
                    "你是一个 JSON 修复器。\n"
                    "你的任务是把输入内容修复为符合目标结构的合法 JSON。\n"
                    "只能输出 JSON，不要输出 Markdown，不要输出解释。"
                ),
            ),
            LLMMessage(
                role=LLMRole.USER,
                content=(
                    "目标 JSON Schema：\n"
                    f"{schema.model_json_schema()}\n"
                    "\n"
                    f"上一次输出（第 {attempt} 次修复）：\n"
                    f"{current_text}\n"
                    "\n"
                    "解析错误：\n"
                    f"{last_error.detail if last_error else '未知错误'}\n"
                    "\n"
                    "请修复为合法 JSON。"
                ),
            ),
        ]

        repair_request = LLMRequest(
            model=model,
            messages=repair_messages,
            temperature=0,
            stream=False,
            response_format=build_json_object_response_format(),
        )

        repair_response = await llm_provider.chat(repair_request)
        current_text = repair_response.content

        try:
            return parse_structured_output(raw_text=current_text, schema=schema)
        except StructuredOutputParseError as e:
            last_error = e
            # 继续下一轮重试

    # 重试耗尽
    raise AppException(
        message=f"结构化输出解析失败，已重试 {max_retries} 次",
        code=ErrorCode.LLM_CALL_FAILED,
        status_code=502,
        data={
            "schema": schema.__name__,
            "max_retries": max_retries,
            "last_error": last_error.detail if last_error else None,
            "raw_text_preview": current_text[:500],
        },
    )