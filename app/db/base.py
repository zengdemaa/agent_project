from sqlalchemy.orm import DeclarativeBase,Mapped, mapped_column
from sqlalchemy import DateTime,func
from datetime import datetime
# 映射关系

class Base(DeclarativeBase):
    # 所有表自动带上这两个字段
    # server_default数据库侧默认值
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())