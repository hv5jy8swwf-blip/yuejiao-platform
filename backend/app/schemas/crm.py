from pydantic import BaseModel, Field
from typing import Optional


class LeadCreate(BaseModel):
    customer_name: str
    phone: str
    email: Optional[str] = None
    education: Optional[str] = None
    target_country: Optional[str] = None
    target_project: Optional[str] = None
    background_info: Optional[str] = None
    source: Optional[str] = None


class LeadAiCreate(BaseModel):
    content: str = Field(..., description="自然语言描述")


class LeadStatusUpdate(BaseModel):
    status: str
    remark: Optional[str] = None


class FollowRecordCreate(BaseModel):
    follow_type: str
    content: str
    next_follow_time: Optional[str] = None
    next_follow_content: Optional[str] = None


class Nl2SqlQuery(BaseModel):
    query: str = Field(..., description="自然语言查询")


class LeadUpdate(BaseModel):
    customer_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    education: Optional[str] = None
    target_country: Optional[str] = None
    target_project: Optional[str] = None
    background_info: Optional[str] = None
    source: Optional[str] = None


class LeadTagCreate(BaseModel):
    tag_name: str = Field(..., max_length=50, description="标签名称")
