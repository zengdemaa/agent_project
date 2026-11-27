from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException, status
from redis.asyncio import Redis

from app.schemas.response import ApiResponse
from app.schemas.document import DocumentParseRequest, DocumentParseResponse
from app.dependencies.redis import get_redis_client
# 根据你的目录结构导入 service
from app.service.document_service import (
    create_parse_task,
    get_task_state,
    process_document_background,
)

router = APIRouter()


@router.post(
    "/documents/parse",
    response_model=ApiResponse[dict],
    summary="上传文档并异步解析",
    name="parseDocument"
)
async def parse_document(
        request: DocumentParseRequest,
        background_tasks: BackgroundTasks,
        redis: Redis = Depends(get_redis_client),
):
    # 1. 创建任务，存入 Pending 状态
    task_id = await create_parse_task(redis, request)

    # 2. 丢入后台慢慢跑
    background_tasks.add_task(
        process_document_background,
        redis=redis,
        task_id=task_id,
        filename=request.filename,
    )

    # 3. 瞬间返回 task_id 给前端
    return ApiResponse[dict](
        data={"task_id": task_id, "status": "pending"}
    )


@router.get(
    "/documents/tasks/{task_id}",
    response_model=ApiResponse[dict],
    summary="查询文档解析进度",
    name="getDocumentParseTask"
)
async def get_document_task(
        task_id: str,
        redis: Redis = Depends(get_redis_client),
):
    state = await get_task_state(redis, task_id)

    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在或已过期"
        )

    return ApiResponse[dict](data=state)