import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    # 创建用户；参数：db会话、用户名、角色（默认user）、可选指定user_id；返回User ORM对象
    async def create(
        self,
        db: AsyncSession,
        username: str,
        role: str = "user",
        user_id: str | None = None,
    ) -> User:
        user = User(
            id=user_id or f"u_{uuid.uuid4().hex[:8]}",
            username=username,
            role=role,
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    # 根据用户id查询用户；参数：db会话、user_id；找到返回User ORM对象，不存在返回None
    async def get_by_id(
        self,
        db: AsyncSession,
        user_id: str,
    ) -> User | None:
        stmt = select(User).where(User.id == user_id)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    # 根据用户名查询用户；参数：db会话、username；找到返回User ORM对象，不存在返回None
    async def get_by_username(
        self,
        db: AsyncSession,
        username: str,
    ) -> User | None:
        stmt = select(User).where(User.username == username)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()

    # 分页查询用户列表；参数：db会话、偏移offset、条数limit、only_active是否只查启用用户（默认True）；返回User ORM列表
    async def list(
        self,
        db: AsyncSession,
        offset: int = 0,
        limit: int = 10,
        only_active: bool = True,
    ) -> list[User]:
        stmt = select(User)
        if only_active:
            stmt = stmt.where(User.is_active.is_(True))
        stmt = stmt.order_by(User.created_at.desc()).offset(offset).limit(limit)
        result = await db.execute(stmt)
        return list(result.scalars().all())

    # 更新用户字段；参数：db会话、user实体、**fields可变参（要更新的字段）；返回更新后的User ORM对象
    async def update(
        self,
        db: AsyncSession,
        user: User,
        **fields,
    ) -> User:
        for k, v in fields.items():
            if hasattr(user, k):
                setattr(user, k, v)
        await db.commit()
        await db.refresh(user)
        return user

    # 禁用用户（软删除）；参数：db会话、user实体；把is_active设为false，返回更新后的User ORM对象
    async def deactivate(
        self,
        db: AsyncSession,
        user: User,
    ) -> User:
        user.is_active = False
        await db.commit()
        await db.refresh(user)
        return user


user_repository = UserRepository()