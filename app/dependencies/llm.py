from app.llm.base import BaseLLMProvider
from app.llm.factory import LLMProviderFactory
from app.schemas.chat import ChatRequest


# 方便后面depends注入
async def get_llm_provider(request: ChatRequest) -> BaseLLMProvider:
    # 直接从请求体里获取用户传入的 model
    # 如果用户没传，Factory 内部会回退到 settings.default_model
    return LLMProviderFactory.create(request.model)


def get_llm_provider_by_model(model: str) -> BaseLLMProvider:
    return LLMProviderFactory.create(model)