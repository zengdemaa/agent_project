import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation
from app.models.message import Message

from app.schemas.chat import ChatMessage, MessageRole
from app.schemas.conversation import ConversationCreateRequest


class ConversationRepository:
    async def create(
        self,
        db: AsyncSession,
        request: ConversationCreateRequest,
        user_id: str,
    ) -> Conversation:
        # 构造ORM实体对象
        conversation = Conversation(
            id=f"c_{uuid.uuid4().hex[:8]}",
            title=request.title,
            user_id=user_id,
        )
        # 加入db会话的待提交队列
        db.add(conversation)
        # 提交事务
        await db.commit()
        # 刷新,从数据库拿回最新数据
        await db.refresh(conversation)

        return conversation

    async def get_messages(
        self,
        db: AsyncSession,
        conversation_id: str,
    ) -> list[ChatMessage]:
        # 构造SQL语句：select * from message where conversation_id = ? order by created_at asc
        stmt = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())# # 按时间升序：先发送的消息排在前面
        )

        result = await db.execute(stmt)
        messages = result.scalars().all()

        return [
            ChatMessage(
                role=MessageRole(message.role),
                content=message.content,
            )
            for message in messages
        ]

    async def add_message(
        self,
        db: AsyncSession,
        conversation_id: str,
        role: str,
        content: str,
        model: str | None = None,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        total_tokens: int = 0,
        status: str = "completed",
    ) -> Message:
        message = Message(
            id=f"m_{uuid.uuid4().hex[:8]}",
            conversation_id=conversation_id,# # 关键外键：标记这条消息属于哪一个会话
            role=role,
            content=content,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            status=status,
        )

        db.add(message)
        await db.commit()
        await db.refresh(message)

        return message
    # 根据conversation_id查询数据库是否存在对话,存在就返回对话
    async def get_by_id(
        self,
        db: AsyncSession,
        conversation_id: str,
        user_id: str | None = None,
    ) -> Conversation | None:
        stmt = select(Conversation).where(Conversation.id == conversation_id)
        if user_id is not None:
            stmt = stmt.where(Conversation.user_id == user_id)
        result = await db.execute(stmt)

        return result.scalar_one_or_none()

    # 获取会话数据
    async def list_conversations(
        self,
        db: AsyncSession,
        offset: int = 0,
        limit: int = 10,
    ) -> list[Conversation]:
        stmt = (
            select(Conversation)
            .order_by(Conversation.created_at.desc())
            .offset(offset)
            .limit(limit)
        )

        result = await db.execute(stmt)

        return list(result.scalars().all())

    #
    async def list_by_user(
        self,
        db: AsyncSession,
        user_id: str,
        offset: int = 0,
        limit: int = 10,
    ) -> list[Conversation]:
        stmt = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await db.execute(stmt)
        return list(result.scalars().all())

conversation_repository = ConversationRepository()