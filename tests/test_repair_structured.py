import asyncio
from pydantic import BaseModel
from typing import Literal
from app.llm.base import BaseLLMProvider
from app.dependencies.llm import get_llm_provider_by_model
from app.structured_outputs.retry import parse_or_repair_structured_output
from app.core.exceptions import AppException
from app.structured_outputs.schemas import ContentModerationOutput


# 测试用的简单schema
class DemoOutput(BaseModel):
    risk_level: Literal["low", "medium", "high"]
    action: Literal["pass", "review", "reject"]
    reason: str


async def main():
    llm_provider: BaseLLMProvider = get_llm_provider_by_model("deepseek-chat")
    schema = DemoOutput

    print("===== Case1：正常合法JSON，直接返回，不重试 =====")
    raw1 = '''{"risk_level":"low","action":"pass","reason":"内容正常"}'''
    res1 = await parse_or_repair_structured_output(
            raw_text=raw1,
            schema=ContentModerationOutput,
            model="deepseek-chat",
            llm_provider=llm_provider
        )
    print(res1.model_dump(), "\n")

    print("===== Case2：坏JSON（markdown ```json包裹），触发修复重试 =====")
    raw2 = """
```json
{
    "risk_level": "high",
    "action": "reject",
    "reason": "包含诈骗话术"
}
"""
    res2 = await parse_or_repair_structured_output(
            raw_text=raw2,
            schema=ContentModerationOutput,
            model="deepseek-chat",
            llm_provider=llm_provider
        )
    print(res2.model_dump(), "\n")

    print ("===== Case 3：纯乱文本，重试耗尽，预期抛出 AppException =====")
    raw_bad = "今天天气不错，随便聊聊，没有 json"
    try:
        res3 = await parse_or_repair_structured_output (
            raw_text=raw_bad,
            schema=ContentModerationOutput,
            model="deepseek-chat",
            llm_provider=llm_provider
        )
        print (res3.model_dump ())
    except AppException as exc:
        print (f"✅ 捕获预期异常")
        print (f"msg: {exc.message}")
        print (f"code: {exc.code}")
        print (f"data: {exc.data}\n")

if __name__ == "__main__":
    asyncio.run(main())