import asyncio

from app.dependencies.database import get_db_session,MockDBSession

async def get_db(
    db: MockDBSession
):
    sql_result = await db.execute("SELECT * FROM conversations")
    return sql_result

async def main():
    # 手动触发生成器，模拟 FastAPI 做的事
    gen = get_db_session()
    db = await gen.__anext__()
    try:
        res = await get_db(db)
        print(res)
    finally:
        # 触发 finally 里的 close
        try:
            await gen.__anext__()
        except StopAsyncIteration:
            pass

if __name__ == "__main__":
    asyncio.run(main())