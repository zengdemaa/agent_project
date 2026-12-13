from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from typing import Optional

from app.dependencies.auth import get_current_user
from app.langgraph_memory.service import langgraph_memory_service
from app.schemas.response import ApiResponse
from app.schemas.user import CurrentUser


router = APIRouter()


class MemoryChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    conversation_id: str = Field(..., min_length=1)
    tenant_id: str = Field(default="tenant_001")

class MemoryAuditRequest(BaseModel):
    memory_key: str
    tenant_id: str = Field(default="tenant_001")
    memory_type: str = Field(default="preferences")

class MemoryUpdateRequest(BaseModel):
    memory_key: str
    payload: dict
    tenant_id: str = Field(default="tenant_001")
    memory_type: str = Field(default="preferences")

class MemoryDeleteRequest(BaseModel):
    memory_key: str
    tenant_id: str = Field(default="tenant_001")
    memory_type: str = Field(default="preferences")

class MemoryExpireRequest(BaseModel):
    memory_key: str
    ttl_seconds: int
    tenant_id: str = Field(default="tenant_001")
    memory_type: str = Field(default="preferences")


@router.post(
    "/langgraph/memory/chat",
    response_model=ApiResponse[dict],
)
async def memory_chat(
    request: MemoryChatRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[dict]:
    result = langgraph_memory_service.chat(
        tenant_id=request.tenant_id,
        user_id=current_user.user_id,
        conversation_id=request.conversation_id,
        question=request.question,
    )

    return ApiResponse[dict](
        data=result
    )


@router.get(
    "/langgraph/memory/list",
    response_model=ApiResponse[list[dict]],
)
async def list_memory(
    tenant_id: str = "tenant_001",
    memory_type: str = "preferences",
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[list[dict]]:
    result = langgraph_memory_service.list_memories(
        tenant_id=tenant_id,
        user_id=current_user.user_id,
        memory_type=memory_type,
    )

    return ApiResponse[list[dict]](
        data=result
    )

@router.get(
    "/langgraph/memory/audit",
    response_model=ApiResponse[Optional[dict]],
)
async def audit_memory(
    memory_key: str,
    tenant_id: str = "tenant_001",
    memory_type: str = "preferences",
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[Optional[dict]]:
    data = langgraph_memory_service.memory_audit(
        tenant_id=tenant_id,
        user_id=current_user.user_id,
        memory_key=memory_key,
        memory_type=memory_type,
    )
    return ApiResponse(data=data)

@router.post(
    "/langgraph/memory/update",
    response_model=ApiResponse[bool],
)
async def update_memory(
    req: MemoryUpdateRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[bool]:
    ok = langgraph_memory_service.memory_update(
        tenant_id=req.tenant_id,
        user_id=current_user.user_id,
        memory_key=req.memory_key,
        payload=req.payload,
        memory_type=req.memory_type,
    )
    return ApiResponse(data=ok)

@router.post(
    "/langgraph/memory/delete",
    response_model=ApiResponse[bool],
)
async def delete_memory(
    req: MemoryDeleteRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[bool]:
    ok = langgraph_memory_service.memory_delete(
        tenant_id=req.tenant_id,
        user_id=current_user.user_id,
        memory_key=req.memory_key,
        memory_type=req.memory_type,
    )
    return ApiResponse(data=ok)

@router.post(
    "/langgraph/memory/expire",
    response_model=ApiResponse[bool],
)
async def expire_memory(
    req: MemoryExpireRequest,
    current_user: CurrentUser = Depends(get_current_user),
) -> ApiResponse[bool]:
    ok = langgraph_memory_service.memory_expire(
        tenant_id=req.tenant_id,
        user_id=current_user.user_id,
        memory_key=req.memory_key,
        ttl_seconds=req.ttl_seconds,
        memory_type=req.memory_type,
    )
    return ApiResponse(data=ok)