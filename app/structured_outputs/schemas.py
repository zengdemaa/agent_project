from typing import Literal

from pydantic import BaseModel, Field

# 意图分类识别
class IntentClassificationOutput(BaseModel):
    intent: Literal[
        "query_order",
        "refund",
        "logistics",
        "product_question",
        "human_service",
        "other",
    ] = Field(..., description="用户意图")

    confidence: float = Field(..., ge=0, le=1, description="置信度")

    need_order_id: bool = Field(default=False,description="是否需要用户提供订单号")
    reply_strategy: Literal[
        "answer_directly",
        "ask_order_id",
        "call_tool",
        "transfer_human",
        "reject",
    ] = Field(..., description="回复策略")

    reason: str = Field(..., description="判断原因")

# RAG 结构化输出
class RAGStructuredAnswerOutput(BaseModel):
    answer: str = Field(..., description="最终回答")

    is_answered: bool = Field(
        ...,
        description="是否根据知识库回答了问题",
    )

    citations: list[str] = Field(
        default_factory=list,
        description="引用文档 ID 列表",
    )

    missing_info: str | None = Field(
        default=None,
        description="如果无法回答，缺少什么信息",
    )

    confidence: float = Field(
        default=0,
        ge=0,
        le=1,
        description="回答置信度",
    )

# Agent 规划步骤
class AgentPlanStep(BaseModel):
    step_id: int = Field(..., ge=1, description="步骤序号")

    name: str = Field(..., description="步骤名称")

    action_type: Literal[
        "think",
        "tool_call",
        "respond",
    ] = Field(..., description="动作类型")

    tool_name: str | None = Field(
        default=None,
        description="需要调用的工具名称",
    )

    arguments: dict = Field(
        default_factory=dict,
        description="工具参数",
    )

    reason: str = Field(..., description="为什么需要这一步")

# Agent 规划输出
class AgentPlanOutput(BaseModel):
    goal: str = Field(..., description="用户目标")

    need_tools: bool = Field(
        ...,
        description="是否需要调用工具",
    )

    steps: list[AgentPlanStep] = Field(
        ...,
        min_length=1,
        description="执行步骤",
    )

    final_response_style: Literal[
        "short",
        "detailed",
        "customer_service",
    ] = Field(
        default="short",
        description="最终回复风格",
    )

# 简历优化输出
class ResumeOptimizationOutput(BaseModel):
    problems: list[str] = Field(
        default_factory=list,
        description="简历存在的问题",
    )

    suggestions: list[str] = Field(
        default_factory=list,
        description="优化建议",
    )

    rewritten_text: str = Field(
        ...,
        description="改写后的简历内容",
    )

# 订单信息抽取
class OrderInfoExtractOutput(BaseModel):
    order_id: str | None = Field(None, description="提取到的订单号")
    phone_last4: str | None = Field(None, description="手机号后4位")
    has_required_info: bool = Field(..., description="是否已经拿到全部必要信息")
    missing_fields: list[Literal["order_id", "phone_last4"]] = Field(
        default_factory=list,
        description="缺失的字段名称列表，只能是 order_id / phone_last4"
    )

# 内容审核  
class ContentModerationOutput(BaseModel):
    risk_level: Literal["low", "medium", "high"] = Field(..., description="风险等级：low低、medium中、high高")
    categories: list[str] = Field(default_factory=list, description="风险标签列表，无风险为空数组")
    action: Literal["pass", "review", "reject"] = Field(..., description="处置动作：pass放行 / review人工复核 / reject拒绝")
    reason: str = Field(..., description="判定理由")