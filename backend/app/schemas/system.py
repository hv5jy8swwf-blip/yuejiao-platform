from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=50)
    password: str = Field(..., min_length=6, max_length=50)
    real_name: str = Field(..., max_length=50)
    user_type: str = Field(..., pattern=r"^(ADMIN|EMPLOYEE|STUDENT|VISITOR)$")
    employee_role: Optional[str] = Field(None, pattern=r"^(admin|manager|staff)?$")
    dept_id: Optional[int] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role_ids: Optional[List[int]] = None


class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    dept_id: Optional[int] = None
    employee_role: Optional[str] = None
    status: Optional[str] = None
    role_ids: Optional[List[int]] = None


class RoleCreate(BaseModel):
    role_name: str = Field(..., max_length=50)
    role_code: str = Field(..., max_length=50)
    description: Optional[str] = None
    menu_ids: Optional[List[int]] = None


class MenuCreate(BaseModel):
    menu_name: str = Field(..., max_length=50)
    path: Optional[str] = None
    component: Optional[str] = None
    perms: Optional[str] = None
    icon: Optional[str] = None
    sort: int = 0
    parent_id: int = 0
    menu_type: str = Field(..., pattern=r"^(catalog|menu|button)$")
    visible: bool = True


class MenuUpdate(BaseModel):
    menu_name: Optional[str] = None
    path: Optional[str] = None
    component: Optional[str] = None
    perms: Optional[str] = None
    icon: Optional[str] = None
    sort: Optional[int] = None
    parent_id: Optional[int] = None
    menu_type: Optional[str] = None
    visible: Optional[bool] = None


class DeptCreate(BaseModel):
    dept_name: str = Field(..., max_length=50)
    dept_code: str = Field(..., max_length=50)
    parent_id: int = 0
    sort: int = 0
    leader: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    status: str = "正常"


class EmailTemplateCreate(BaseModel):
    template_code: str = Field(..., max_length=50)
    template_name: str = Field(..., max_length=100)
    subject: str = Field(..., max_length=200)
    content: str
    status: str = "正常"
