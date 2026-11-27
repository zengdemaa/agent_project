from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.database import get_db_session
from app.dependencies.pagination import PaginationParams
from app.schemas.response import ApiResponse
from app.schemas.user import (
    UserCreateRequest,
    UserListResponse,
    UserResponse,
    UserUpdateRequest,
)
from app.service.user_service import (
    create_user,
    deactivate_user,
    get_user,
    list_users,
    update_user,
)

router = APIRouter()


@router.post("/users", response_model=ApiResponse[UserResponse], status_code=201)
async def create_new_user(
    request: UserCreateRequest,
    db: AsyncSession = Depends(get_db_session),
) -> ApiResponse[UserResponse]:
    result = await create_user(db=db, request=request)
    return ApiResponse[UserResponse](data=result)


@router.get("/users", response_model=ApiResponse[UserListResponse])
async def list_all_users(
    pagination: PaginationParams = Depends(PaginationParams),
    only_active: bool = True,
    db: AsyncSession = Depends(get_db_session),
) -> ApiResponse[UserListResponse]:
    items = await list_users(
        db=db,
        offset=pagination.offset,
        limit=pagination.page_size,
        only_active=only_active,
    )
    return ApiResponse[UserListResponse](
        data=UserListResponse(
            page=pagination.page,
            page_size=pagination.page_size,
            offset=pagination.offset,
            items=items,
        )
    )


@router.get("/users/{user_id}", response_model=ApiResponse[UserResponse])
async def get_single_user(
    user_id: str = Path(..., description="用户 ID"),
    db: AsyncSession = Depends(get_db_session),
) -> ApiResponse[UserResponse]:
    result = await get_user(db=db, user_id=user_id)
    return ApiResponse[UserResponse](data=result)


@router.patch("/users/{user_id}", response_model=ApiResponse[UserResponse])
async def update_existing_user(
    request: UserUpdateRequest,
    user_id: str = Path(..., description="用户 ID"),
    db: AsyncSession = Depends(get_db_session),
) -> ApiResponse[UserResponse]:
    result = await update_user(db=db, user_id=user_id, request=request)
    return ApiResponse[UserResponse](data=result)


@router.delete("/users/{user_id}", response_model=ApiResponse[UserResponse])
async def deactivate_existing_user(
    user_id: str = Path(..., description="用户 ID"),
    db: AsyncSession = Depends(get_db_session),
) -> ApiResponse[UserResponse]:
    result = await deactivate_user(db=db, user_id=user_id)
    return ApiResponse[UserResponse](data=result)