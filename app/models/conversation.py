from datetime import datetime

from sqlalchemy import DateTime, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    user_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="conversations",
    )
    # relationship表示一对多个关系
    messages = relationship(
        "Message",
        # 双向绑定
        back_populates="conversation",
        # 级联规则
        # all`：新增、修改、删除等操作自动同步
        # delete-orphan`：如果一条消息脱离了这个会话的 messages 集合，就自动删掉这条消息
        cascade="all, delete-orphan",
    )