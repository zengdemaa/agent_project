import asyncio
import uuid
from redis.asyncio import Redis
from app.redis.cache import set_document_parse_state, get_document_parse_state
from app.schemas.document import DocumentParseRequest, DocumentParseResponse
from app.core.logging import get_logger

logger = get_logger(__name__)


# 这个函数是丢给 BackgroundTasks 在后台偷偷跑的
async def process_document_background(redis: Redis, task_id: str, filename: str):
    try:
        # 1. 模拟排队解析
        await asyncio.sleep(2)
        await set_document_parse_state(redis, task_id, {
            "task_id": task_id, "status": "running", "progress": 30, "filename": filename
        })

        # 2. 模拟提取文本（耗时操作）
        await asyncio.sleep(3)
        await set_document_parse_state(redis, task_id, {
            "task_id": task_id, "status": "running", "progress": 80, "filename": filename
        })

        # 3. 模拟解析完成
        await asyncio.sleep(2)
        await set_document_parse_state(redis, task_id, {
            "task_id": task_id, "status": "success", "progress": 100,
            "filename": filename, "extracted_text": "这是从文档里提取出来的内容..."
        })
        logger.info(f"document_parse_success task_id={task_id}")

    except Exception as e:
        logger.error(f"document_parse_failed task_id={task_id} error={e}")
        await set_document_parse_state(redis, task_id, {
            "task_id": task_id, "status": "failed", "error": str(e)
        })


async def create_parse_task(redis: Redis, request: DocumentParseRequest):
    task_id = f"task_{uuid.uuid4().hex[:8]}"

    # 初始化状态为 pending（排队中）
    await set_document_parse_state(redis, task_id, {
        "task_id": task_id, "status": "pending", "progress": 0, "filename": request.filename
    })
    return task_id


async def get_task_state(redis: Redis, task_id: str):
    return await get_document_parse_state(redis, task_id)