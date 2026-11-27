import asyncio

from app.llm.factory import LLMProviderFactory
from app.service.structured_output_service import structured_output_service

async def main():
    provider = LLMProviderFactory.create("deepseek")
    cases = [
        ("请问怎么申请退款", "正常咨询"),
        ("加微信，给你低价货源", "引流广告"),
        ("刷单返利，稳赚不赔", "诈骗高风险"),
        ("你真是太蠢了", "辱骂"),
    ]
    for text, desc in cases:
        print(f"\n===== 测试case: {desc} =====")
        result = await structured_output_service.moderate_content(
            content=text,
            model="deepseek-chat",
            llm_provider=provider
        )
        print("text:", text)
        print(result.model_dump())
        print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())
