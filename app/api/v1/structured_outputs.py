from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.dependencies.auth import get_current_user
from app.dependencies.llm import get_llm_provider_by_model
from app.llm.base import BaseLLMProvider
from app.schemas.response import ApiResponse
from app.schemas.user import CurrentUser
from app.service.structured_output_service import structured_output_service
from app.structured_outputs.schemas import (
    AgentPlanOutput,
    IntentClassificationOutput,
    RAGStructuredAnswerOutput,
    OrderInfoExtractOutput,
    ContentModerationOutput,
)


router = APIRouter()


class IntentClassificationRequest(BaseModel):
    question: str = Field(..., min_length=1, description="用户问题")
    model: str = Field(default="deepseek-chat", description="模型名称")
    user_question: bool = Field(default=False,description="模型名称")

class RAGStructuredRequest(BaseModel):
    question: str = Field(..., min_length=1, description="用户问题")
    retrieved_context: str = Field(..., description="检索到的知识库上下文")
    model: str = Field(default="deepseek-chat", description="模型名称")


class AgentPlanRequest(BaseModel):
    goal: str = Field(..., min_length=1, description="用户目标")
    available_tools: str = Field(..., description="可用工具列表")
    constraints: str = Field(default="无", description="约束条件")
    model: str = Field(default="deepseek-chat", description="模型名称")

class OrderInfoExtractRequest(BaseModel):
    user_text: str = Field(..., min_length=1, description="用户输入对话文本")
    model: str = Field(default="deepseek-chat", description="模型名称")

class ContentModerationRequest(BaseModel):
    content: str = Field(..., min_length=1, description="待审核文本")
    model: str = Field(default="deepseek-chat")


@router.post(
    "/structured/intent",
    response_model=ApiResponse[IntentClassificationOutput],
)
async def classify_intent(
    request: IntentClassificationRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[IntentClassificationOutput]:
    llm_provider = get_llm_provider_by_model(request.model)
    result = await structured_output_service.classify_intent(
        user_question=request.question,
        model=request.model,
        llm_provider=llm_provider,
    )

    return ApiResponse[IntentClassificationOutput](
        data=result
    )


@router.post(
    "/structured/rag-answer",
    response_model=ApiResponse[RAGStructuredAnswerOutput],
)
async def generate_rag_structured_answer(
    request: RAGStructuredRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[RAGStructuredAnswerOutput]:
    llm_provider = get_llm_provider_by_model(request.model)
    result = await structured_output_service.generate_rag_answer(
        user_question=request.question,
        retrieved_context=request.retrieved_context,
        model=request.model,
        llm_provider=llm_provider,
    )

    return ApiResponse[RAGStructuredAnswerOutput](
        data=result
    )


@router.post(
    "/structured/agent-plan",
    response_model=ApiResponse[AgentPlanOutput],
)
async def plan_agent(
    request: AgentPlanRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[AgentPlanOutput]:
    llm_provider = get_llm_provider_by_model(request.model)
    result = await structured_output_service.plan_agent_task(
        user_goal=request.goal,
        available_tools=request.available_tools,
        constraints=request.constraints,
        model=request.model,
        llm_provider=llm_provider,
    )

    return ApiResponse[AgentPlanOutput](
        data=result
    )

@router.post(
    "/structured/order-extract",
    response_model=ApiResponse[OrderInfoExtractOutput],
)
async def extract_order_info(
    request: OrderInfoExtractRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[OrderInfoExtractOutput]:
    llm_provider = get_llm_provider_by_model(request.model)
    result = await structured_output_service.extract_order_info(
        user_text=request.user_text,
        model=request.model,
        llm_provider=llm_provider,
    )
    return ApiResponse[OrderInfoExtractOutput](data=result)


@router.post(
    "/structured/content-moderation",
    response_model=ApiResponse[ContentModerationOutput],
)
async def moderate_content(
    req: ContentModerationRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[ContentModerationOutput]:
    llm_provider = get_llm_provider_by_model(req.model)
    res = await structured_output_service.moderate_content(
        content=req.content,
        model=req.model,
        llm_provider=llm_provider
    )
    return ApiResponse[ContentModerationOutput](data=res)