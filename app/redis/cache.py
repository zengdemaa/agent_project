import json
from redis.asyncio import Redis
import hashlib

from app.core.config import settings
from app.schemas.chat import ChatMessage, MessageRole
from app.redis.keys import (
    conversation_recent_messages_key,
    chat_response_cache_key,
    api_key_cache_key,
    rag_query_cache_key,
    verification_code_key,
    document_parse_state_key
)

# 消息存入redis
async def cache_recent_messages(
    redis: Redis,
    conversation_id: str,
    messages: list[ChatMessage],
    ttl_seconds: int | None = None,
):
    key: str = conversation_recent_messages_key(conversation_id)

    data = [
        {
            "role": message.role.value,
            "content": message.content,
        }
        for message in messages
    ]

    await redis.set(
        key,
        json.dumps(data, ensure_ascii=False),# 字典列表序列化成 JSON 字符串
        ex=ttl_seconds or settings.redis_default_ttl_seconds,# 缓存时间
    )

# 从redis获取数据
async def get_cached_recent_messages(
        redis: Redis,
        conversation_id: str,
) -> list[ChatMessage] | None:
    key: str = conversation_recent_messages_key(conversation_id)
    value = await redis.get(key)

    if not value:
        return None

    data = json.loads(value)

    return [
        ChatMessage(
            role=MessageRole(item["role"]),
            content=item["content"],
        )
        for item in data
    ]
# 把用户的问题成一串 16 位的乱码
def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]

# 拿着问题的哈希去 Redis 里查。查到了直接返回答案
async def get_cached_chat_response(
    redis: Redis,
    question: str,
) -> str | None:
    key = chat_response_cache_key(hash_text(question))
    return await redis.get(key)

# 把大模型生成的回答存进 Redis
async def cache_chat_response(
    redis: Redis,
    question: str,
    answer: str,
    ttl_seconds: int = 300,
):
    key = chat_response_cache_key(hash_text(question))

    await redis.set(
        key,
        answer,
        ex=ttl_seconds,
    )

# 读取 x-api-key
#  ↓
# 对 api_key 做 hash
#  ↓
# 先查 Redis
#  ↓
# 命中，直接拿 user_id
#  ↓
# 未命中，查 PostgreSQL
#  ↓
# 写入 Redis

async def cache_api_key_user(
    redis: Redis,
    api_key_hash: str,
    user_id: str,
    ttl_seconds: int = 600,
):
    key = api_key_cache_key(api_key_hash)

    await redis.set(
        key,
        user_id,
        ex=ttl_seconds,
    )


async def get_cached_api_key_user(
    redis: Redis,
    api_key_hash: str,
) -> str | None:
    key = api_key_cache_key(api_key_hash)

    return await redis.get(key)



async def cache_rag_result(
        redis: Redis,
        question_hash: str,
        knowledge_base_id: str,
        result_dict: dict,
        ttl_seconds: int = 600,
):
    key = rag_query_cache_key(question_hash, knowledge_base_id)

    # 转成 JSON 字符串存入 Redis，ensure_ascii=False 保证中文可读
    await redis.set(
        key,
        json.dumps(result_dict, ensure_ascii=False),
        ex=ttl_seconds,
    )


async def get_cached_rag_result(
        redis: Redis,
        question_hash: str,
        knowledge_base_id: str,
) -> dict | None:
    key = rag_query_cache_key(question_hash, knowledge_base_id)
    value = await redis.get(key)

    if not value:
        return None

    return json.loads(value)


async def cache_verification_code(
        redis: Redis,
        email: str,
        code: str,  # <--- 必须传入验证码字符串
        ttl_seconds: int = 300,  # <--- 300 秒
):
    key = verification_code_key(email)

    # 直接存验证码字符串即可，不需要 JSON
    await redis.set(
        key,
        code,
        ex=ttl_seconds,
    )


async def get_cached_verification_code(
        redis: Redis,
        email: str,
):
    key = verification_code_key(email)
    value = await redis.get(key)

    if not value:
        return None

    return value


async def set_document_parse_state(
    redis: Redis,
    task_id: str,
    state: dict,
    ttl_seconds: int = 3600,
):
    key = document_parse_state_key(task_id)
    await redis.set(key, json.dumps(state, ensure_ascii=False), ex=ttl_seconds)

async def get_document_parse_state(
    redis: Redis,
    task_id: str,
) -> dict | None:
    key = document_parse_state_key(task_id)
    value = await redis.get(key)
    if not value:
        return None
    return json.loads(value)