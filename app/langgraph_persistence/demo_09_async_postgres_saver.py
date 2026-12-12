import asyncio
import selectors

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.langgraph_persistence.graph_factory import build_persistence_graph
from app.langgraph_persistence.schemas import create_initial_state


DB_URI = "postgresql://postgres:123456@localhost:5432/ai_agent_course?sslmode=disable"


async def main():
    config = {
        "configurable": {
            "thread_id": "thread_async_postgres_demo_001"
        }
    }
    # 连接数据库作为checkpointer
    async with AsyncPostgresSaver.from_conn_string(DB_URI) as checkpointer:
        # 第一次使用时需要执行 setup。
        # 生产环境建议放到启动初始化或部署迁移流程中。
        # 创建数据表
        await checkpointer.setup()
        # 传入checkpointer构建graph图
        app = build_persistence_graph(
            checkpointer=checkpointer,
        )

        result = await app.ainvoke(
            create_initial_state("我的订单 10002 可以退款吗？"),
            config=config,
        )

        print("final_answer:")
        print(result["final_answer"])

        snapshot = await app.aget_state(config)

        print("=" * 80)
        print("checkpoint config:")
        print(snapshot.config)


if __name__ == "__main__":
    def factory():
        return asyncio.SelectorEventLoop(selectors.SelectSelector())
    asyncio.run(main(), loop_factory=factory)