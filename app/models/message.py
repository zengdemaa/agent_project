from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, Integer, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # 告诉 PostgreSQL：`message.conversation_id` 是外键，引用 `conversation` 表的主键 `id`
    conversation_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("conversations.id"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str | None] = mapped_column(String(100), nullable=True)

    prompt_tokens: Mapped[int | None] = mapped_column(Integer, default=0, nullable=True, comment="输入token数量")
    completion_tokens: Mapped[int | None] = mapped_column(Integer, default=0, nullable=True, comment="输出token数量")
    total_tokens: Mapped[int | None] = mapped_column(Integer, default=0, nullable=True, comment="总token")

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="completed",
        server_default=text("'completed'"),
        comment="消息状态：completed / failed / interrupted"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False,
    )

    conversation = relationship(
        "Conversation",
        back_populates="messages",
    )