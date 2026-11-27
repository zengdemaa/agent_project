from app.db.base import Base
from app.db.session import engine

# 必须导入 models，确保 metadata 里能收集到表
from app import models  # noqa: F401


async def init_db():
    async with engine.begin() as conn:
        # create_all:读取已经注册好的 `metadata`
        # 去数据库执行
        # 新建不存在的表
        # 已经存在的表：啥也不干,不会自动新增字段、不会修改字段、不会删字段
        await conn.run_sync(Base.metadata.create_all)