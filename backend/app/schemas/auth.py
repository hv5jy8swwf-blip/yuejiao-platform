from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class LoginRequest(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., description="刷新令牌")


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=50, description="密码")
    real_name: str = Field(..., max_length=50, description="真实姓名")
    phone: str = Field(..., pattern=r"^1\d{10}$", description="手机号")
    email: Optional[str] = Field(None, description="邮箱")
    code: str = Field(..., description="验证码")
    user_type: str = Field(default="VISITOR", pattern=r"^(STUDENT|VISITOR)$", description="用户类型")


class SendCodeRequest(BaseModel):
    target: str = Field(..., description="手机号或邮箱")
    type: str = Field(..., pattern=r"^(register|reset_password)$", description="类型")


class ResetPasswordRequest(BaseModel):
    target: str = Field(..., description="手机号或邮箱")
    code: str = Field(..., description="验证码")
    new_password: str = Field(..., min_length=6, max_length=50, description="新密码")


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., description="原密码")
    new_password: str = Field(..., min_length=6, max_length=50, description="新密码")


class UserInfo(BaseModel):
    id: int
    username: str
    real_name: str
    user_type: str
    employee_role: Optional[str] = None
    dept_id: Optional[int] = None
    dept_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    avatar: Optional[str] = None
    status: str
    roles: List[str] = []
    permissions: List[str] = []
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 7200
    user_info: UserInfo


class TokenRefreshResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int = 7200
