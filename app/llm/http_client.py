import httpx
from app.core.config import settings

def create_llm_http_client(timeout_seconds: settings.llm_timeout_seconds) -> httpx.AsyncClient:
    timeout = httpx.Timeout(
        connect=10,
        read=timeout_seconds,
        write=10,
        pool=10,
    )

    return httpx.AsyncClient(timeout=timeout)