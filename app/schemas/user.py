from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"


class CurrentUser(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    username: str = Field(..., description="用户名")
    role: UserRole = Field(default=UserRole.USER, description="用户角色")
    is_active: bool = Field(default=True, description="是否启用")

class UserCreateRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=100, description="用户名")
    role: UserRole = Field(default=UserRole.USER, description="用户角色")


class UserUpdateRequest(BaseModel):
    # 全部可选：没传的字段 service 不会动（model_dump(exclude_unset=True)）
    username: str | None = Field(default=None, min_length=1, max_length=100)
    role: UserRole | None = None
    is_active: bool | None = None


class UserResponse(BaseModel):
    user_id: str = Field(..., description="用户 ID")
    username: str = Field(..., description="用户名")
    role: UserRole = Field(..., description="用户角色")
    is_active: bool = Field(..., description="是否启用")
    created_at: datetime = Field(..., description="创建时间")

class UserListResponse(BaseModel):
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页条数")
    offset: int = Field(..., description="偏移量")
    items: list[UserResponse] = Field(default_factory=list, description="用户列表")