from app.core.config import settings
from app.llm.base import BaseLLMProvider
from app.llm.factory import LLMProviderFactory
from app.langchain_models.langchain_provider import LangChainLLMProvider
from app.schemas.chat import ChatRequest

# 方便后面depends注入
# async def get_llm_provider(request: ChatRequest) -> BaseLLMProvider:
#     # 直接从请求体里获取用户传入的 model
#     # 如果用户没传，Factory 内部会回退到 settings.default_model
#     return LLMProviderFactory.create(request.model)

# 可拔插架构
async def get_llm_provider():
    if settings.default_llm_provider.startswith("langchain_"):
        provider = settings.default_llm_provider.replace("langchain_", "")

        return LangChainLLMProvider(
            provider=provider,
            model=settings.default_model,
        )

    return LLMProviderFactory.create(
        provider_or_model=settings.default_llm_provider,
    )

def get_llm_provider_by_model(model: str) -> BaseLLMProvider:
    return LLMProviderFactory.create(model)