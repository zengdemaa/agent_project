from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator

from app.llm.schemas import LLMRequest, LLMResponse, LLMStreamChunk

class BaseLLMProvider(ABC):
    # abstractmethod抽象方法
    @abstractmethod
    async def chat(self, request: LLMRequest) -> LLMResponse:
        pass
    # 函数定义上不带 async，内部的 `yield` 自动让它变成 AsyncGenerator 类型
    @abstractmethod
    def stream_chat(
        self,
        request: LLMRequest,
    ) -> AsyncGenerator[LLMStreamChunk, None]:
        pass
