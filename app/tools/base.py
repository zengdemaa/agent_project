import inspect
from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel, Field

# Callable可调用对象
# ... 表示函数参数不做限制，可以接收任意参数
ToolCallable = Callable[..., Awaitable[BaseModel] | BaseModel]
# 返回值支持两种情况：
# 1. BaseModel
#    普通同步函数直接返回 Pydantic 对象
#
# 2. Awaitable[BaseModel]
#    异步函数返回一个可 await 的对象，
#    await 之后最终得到 BaseModel

class ToolDefinition(BaseModel):
    """
    ToolDefinition 用来描述一个完整的 Agent Tool。

    一个 Tool 通常包含：
    1. 工具名称
    2. 工具描述
    3. 入参 Schema
    4. 返回值 Schema
    5. 真正执行的 Python 函数
    6. 是否启用
    7. 是否需要人工确认
    """
    name: str = Field(..., description="工具名称")
    description: str = Field(..., description="工具描述")
    args_schema: type[BaseModel] = Field(..., description="参数 Schema")
    result_schema: type[BaseModel] = Field(..., description="结果 Schema")
    func: ToolCallable = Field(..., description="工具函数")
    enabled: bool = Field(default=True, description="是否启用")
    require_confirm: bool = Field(default=False, description="是否需要人工确认")

    class Config:
        # 就允许保存函数等任意 Python 对象
        arbitrary_types_allowed = True
    # 把我们的工具定义转换成模型 API 需要的 tools 格式
    def to_openai_tool(self) -> dict:
        # 将 Pydantic 参数模型转换成 JSON Schema
        schema = self.args_schema.model_json_schema()
        # 不允许模型随便生成 Schema 中没有定义的额外字段
        schema.setdefault("additionalProperties", False)

        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                # 告诉大模型,调用这个函数时，需要生成哪些参数
                "parameters": schema,
            },
        }
    # 执行工具
    async def execute(self, arguments: dict[str, Any]) -> BaseModel:
        # model_validate 会：
        # 1. 检查字段是否存在
        # 2. 检查类型是否合法
        # 3. 做必要的类型转换
        # 4. 生成 QueryOrderArgs 对象
        #
        # 如果参数不合法，
        # Pydantic 会抛出 ValidationError
        validated_args = self.args_schema.model_validate(arguments)
        # 判断 self.func 本身是不是 async def 定义的异步函数
        if inspect.iscoroutinefunction(self.func):
            # 先转字典然后解包
            return await self.func(**validated_args.model_dump())

        result = self.func(**validated_args.model_dump())
        # 检查返回值能不能 await
        if inspect.isawaitable(result):
            return await result

        return result