from fastapi import APIRouter, Query

router = APIRouter()

@router.get("/search")
# Query增加query校验参数,大致与pydantic的field一致
async def search(
    q: str = Query(..., min_length=1, max_length=50, description="搜索关键词"),
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=10, ge=1, le=100, description="每页数量"),
):
    return {
        "q": q,
        "page": page,
        "page_size": page_size
    }