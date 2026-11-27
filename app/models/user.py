# 用户表
from datetime import datetime
from typing import TYPE_CHECKING

# 引入数据类型
from sqlalchemy import Boolean, DateTime, String
# 映射关系
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.conversation import Conversation

# 定义类的时候就自动放进Base.metadata.tables
class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)  # primary_key=True确认主键
    username: Mapped[str] = mapped_column(String(100), nullable=False)  # nullable=False字段不允许为空
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="user")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False,
    )

    # 一个用户有多个会话
    # lazy="selectin"：避免异步下访问 user.conversations 触发 MissingGreenlet
    conversations: Mapped[list["Conversation"]] = relationship(
        "Conversation",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="selectin",
    )