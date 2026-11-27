from fastapi import APIRouter,Query

router = APIRouter()

@router.get("/chat/simple")
async def simple_chat(
        message: str = Query(...,min_length=1,max_length=100),
):
    return {"message": message}
