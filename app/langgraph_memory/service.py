from datetime import datetime, timezone
from typing import Optional
from app.langgraph_memory.demo_09_ecommerce_memory_graph import build_graph
from app.langgraph_memory.schemas import (
    MemoryContext,
    create_initial_memory_state,
)


class LangGraphMemoryService:
    def __init__(self):
        self.graph, self.store = build_graph()

    def build_thread_id(
        self,
        tenant_id: str,
        user_id: str,
        conversation_id: str,
    ) -> str:
        return f"{tenant_id}:{user_id}:{conversation_id}"

    def _get_namespace(self, tenant_id: str, user_id: str, memory_type: str = "preferences") -> tuple[str, str, str]:
        return (tenant_id, user_id, memory_type)

    def chat(
        self,
        tenant_id: str,
        user_id: str,
        conversation_id: str,
        question: str,
    ) -> dict:
        thread_id = self.build_thread_id(
            tenant_id=tenant_id,
            user_id=user_id,
            conversation_id=conversation_id,
        )

        result = self.graph.invoke(
            create_initial_memory_state(question),
            config={
                "configurable": {
                    "thread_id": thread_id
                }
            },
            context=MemoryContext(
                tenant_id=tenant_id,
                user_id=user_id,
            ),
        )

        return {
            "thread_id": thread_id,
            "answer": result["final_answer"],
            "intent": result["intent"],
            "recalled_memories": result["recalled_memories"],
            "new_memories": result["new_memories"],
            "logs": result["logs"],
        }

    def list_memories(
        self,
        tenant_id: str,
        user_id: str,
        memory_type: str = "preferences",
    ) -> list[dict]:
        namespace = (
            tenant_id,
            user_id,
            memory_type,
        )

        items = self.store.search(namespace)

        return [
            {
                "key": item.key,
                "value": item.value,
            }
            for item in items
        ]

    def memory_audit(
            self,
            tenant_id: str,
            user_id: str,
            memory_key: str,
            memory_type: str = "preferences",
    ) -> Optional[dict]:
        """单条记忆详情审计"""
        namespace = self._get_namespace(tenant_id, user_id, memory_type)
        item = self.store.get(namespace, memory_key)
        if not item:
            return None
        return {
            "key": item.key,
            "value": item.value,
        }

    def memory_delete(
            self,
            tenant_id: str,
            user_id: str,
            memory_key: str,
            memory_type: str = "preferences",
    ) -> bool:
        """删除指定记忆，返回是否成功"""
        namespace = self._get_namespace(tenant_id, user_id, memory_type)
        item = self.store.get(namespace, memory_key)
        if not item:
            return False
        self.store.delete(namespace, memory_key)
        return True

    def memory_update(
            self,
            tenant_id: str,
            user_id: str,
            memory_key: str,
            payload: dict,
            memory_type: str = "preferences",
    ) -> bool:
        """更新：取出旧值合并，避免直接覆盖丢掉原有字段"""
        namespace = self._get_namespace(tenant_id, user_id, memory_type)
        item = self.store.get(namespace, memory_key)
        if not item:
            return False
        new_value = {**item.value, **payload}
        self.store.put(namespace, memory_key, new_value)
        return True

    def memory_expire(
            self,
            tenant_id: str,
            user_id: str,
            memory_key: str,
            ttl_seconds: int,
            memory_type: str = "preferences",
    ) -> bool:
        """给记忆打上业务过期时间戳，不是原生 TTL"""
        namespace = self._get_namespace(tenant_id, user_id, memory_type)
        item = self.store.get(namespace, memory_key)
        if not item:
            return False
        expire_at = datetime.now(timezone.utc).timestamp() + ttl_seconds
        updated = {**item.value, "expire_at": expire_at}
        self.store.put(namespace, memory_key, updated)
        return True

langgraph_memory_service = LangGraphMemoryService()