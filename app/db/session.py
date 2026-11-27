from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings


engine = create_async_engine(
    settings.database_url,
    # 会打印 SQL开关
    echo=settings.debug,
    # 连接池使用连接前先检查连接是否可用
    pool_pre_ping=True,
)
# 每次请求都会通过AsyncSessionLocal()创建一个新的数据库 Session
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)