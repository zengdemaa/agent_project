from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.exceptions import AppException, ErrorCode
from app.schemas.response import ApiResponse


router = APIRouter()

class ToolCallRequest(BaseModel):
    tool_name: str = Field(..., description="工具名称")

@router.post("/tools/mock-call", response_model=ApiResponse[dict])
async def mock_call(request: ToolCallRequest) -> ApiResponse[dict]:
    if request.tool_name == "error_tool":
        raise AppException(
            message="这是一个模拟业务异常",
            code=ErrorCode.LLM_CALL_FAILED,
            status_code=500,
            data={
                "reason": "mock llm failed"
            },
        )

    return ApiResponse[dict](
        data={
            "tool_name": request.tool_name,
            "result": "ok"
        }
    )