from fastapi import APIRouter, Depends
from redis import Redis

from app.core.config import Settings
from app.dependencies.settings import get_app_settings
from app.dependencies.redis import get_redis_client

router = APIRouter()

async def get_request_source() -> str:
    return "fastapi-dependency"

# @router.get("/health")
# async def health(
#     source: str = Depends(get_request_source),
# ):
#     return {
#         "status": "ok",
#         "service": settings.app_name,
#         "env": settings.app_env,
#         "version": settings.app_version,
#         "source": source,
#     }

@router.get("/health")
async def health(
    source: str = Depends(get_request_source),
    settings: Settings = Depends(get_app_settings),
):
    return {
        "status": "ok",
        "service": settings.app_name,
        "env": settings.app_env,
        "version": settings.app_version,
        "source": source,
    }


@router.get("/error-demo")
async def error_demo():
    return {
        "message": "error demo will be implemented in exception chapter"
    }

@router.get("/system-error-demo")
async def system_error_demo():
    result = 1 / 0
    return {
        "result": result
    }

@router.get("/health/redis")
async def redis_health(
    redis: Redis = Depends(get_redis_client),
):
    pong = await redis.ping()

    return {
        "status": "ok" if pong else "error",
        "redis": pong,
    }