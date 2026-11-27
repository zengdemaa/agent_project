import asyncio
import httpx

from app.core.config import settings

async def main():
    if not settings.dashscope_api_key:
        raise RuntimeError("请先在 .env 中配置 DASHSCOPE_API_KEY")

    url = f"{settings.qwen_base_url}/responses"

    headers = {
        "Authorization": f"Bearer {settings.dashscope_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "qwen-plus",
        "input": "请用一句话解释什么是 AI Agent。",
    }

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            url,
            headers=headers,
            json=payload,
        )

        print("status_code:", response.status_code)
        print("response:")
        print(response.text)


if __name__ == "__main__":
    asyncio.run(main())