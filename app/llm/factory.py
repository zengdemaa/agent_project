from app.core.config import settings
from app.llm.base import BaseLLMProvider
from app.llm.providers import DeepSeekProvider, OpenAIProvider, QwenProvider
from app.llm.schemas import LLMProviderName


class LLMProviderFactory:
    @staticmethod
    def create(provider_or_model: LLMProviderName | str | None = None) -> BaseLLMProvider:
        if isinstance(provider_or_model, LLMProviderName):
            provider_name = provider_or_model
        elif isinstance(provider_or_model, str):
            # 如果传的是 "deepseek-chat" 这样的模型名，进行推断
            # 如果传的是 "DEEPSEEK" 这样的枚举值，直接转
            try:
                provider_name = LLMProviderName(provider_or_model.lower())
            except ValueError:
                provider_name = infer_provider_from_model(provider_or_model)
        else:
            provider_name = infer_provider_from_model(settings.default_model)

        if provider_name == LLMProviderName.DEEPSEEK:
            return DeepSeekProvider()

        if provider_name == LLMProviderName.QWEN:
            return QwenProvider()

        if provider_name == LLMProviderName.OPENAI:
            return OpenAIProvider()

        raise ValueError(f"不支持的 LLM Provider：{provider_name}")


def infer_provider_from_model(model: str) -> LLMProviderName:
    if model.startswith("deepseek"):
        return LLMProviderName.DEEPSEEK

    if model.startswith("qwen"):
        return LLMProviderName.QWEN

    if model.startswith("gpt"):
        return LLMProviderName.OPENAI

    return LLMProviderName.DEEPSEEK