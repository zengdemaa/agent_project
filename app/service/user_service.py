from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.repositories.user_repository import user_repository
from app.schemas.user import UserCreateRequest, UserResponse, UserUpdateRequest, UserRole


def _to_response(user: User) -> UserResponse:
    return UserResponse(
        user_id=user.id,
        username=user.username,
        role=UserRole(user.role),
        is_active=user.is_active,
        created_at=user.created_at,
    )

async def create_user(
    db: AsyncSession,
    request: UserCreateRequest,
) -> UserResponse:
    existing = await user_repository.get_by_username(db, request.username)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Username '{request.username}' already exists",
        )

    user = await user_repository.create(
        db,
        username=request.username,
        role=request.role.value,   # 枚举 -> 字符串存库
    )
    return _to_response(user)


async def get_user(
    db: AsyncSession,
    user_id: str,
) -> UserResponse:
    user = await user_repository.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return _to_response(user)


async def list_users(
    db: AsyncSession,
    offset: int = 0,
    limit: int = 10,
    only_active: bool = True,
) -> list[UserResponse]:
    users = await user_repository.list(
        db, offset=offset, limit=limit, only_active=only_active,
    )
    return [_to_response(u) for u in users]


async def update_user(
    db: AsyncSession,
    user_id: str,
    request: UserUpdateRequest,
) -> UserResponse:
    user = await user_repository.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    fields = request.model_dump(exclude_unset=True)

    if "role" in fields and fields["role"] is not None:
        fields["role"] = fields["role"].value

    if "username" in fields and fields["username"] != user.username:
        existing = await user_repository.get_by_username(db, fields["username"])
        if existing is not None and existing.id != user.id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Username '{fields['username']}' already exists",
            )

    allowed = {"username", "role", "is_active"}
    safe_fields = {
        k: v for k, v in fields.items()
        if k in allowed and v is not None
    }

    user = await user_repository.update(db, user, **safe_fields)
    return _to_response(user)


async def deactivate_user(
    db: AsyncSession,
    user_id: str,
) -> UserResponse:
    user = await user_repository.get_by_id(db, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    if user.is_active:
        user = await user_repository.deactivate(db, user)
    return _to_response(user)