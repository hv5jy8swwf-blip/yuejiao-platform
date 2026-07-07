from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ChatSessionCreate(BaseModel):
    user_type: str = "GUEST"
    user_id: Optional[int] = None
    agent_type: str = "customer_service"


class ChatMessageSend(BaseModel):
    content: str = Field(..., description="消息内容")
    stream: bool = True


class PublicChatRequest(BaseModel):
    content: str = Field(..., description="消息内容")
    session_id: Optional[str] = None


class EventCreate(BaseModel):
    event_name: str
    event_type: str = Field(..., pattern=r"^(online|offline)$")
    category: Optional[str] = None
    start_time: datetime
    end_time: datetime
    location: Optional[str] = None
    description: Optional[str] = None
    speaker: Optional[str] = None
    max_participants: Optional[int] = None
    status: str = "未开始"


class EventRegister(BaseModel):
    customer_name: str = ""
    phone: str = ""
    email: Optional[str] = None
    wechat: Optional[str] = None
    remark: Optional[str] = None


class ProjectRecommend(BaseModel):
    education: str = Field(..., description="学历")
    target_country: Optional[str] = Field(None, description="意向国家")
    budget: Optional[str] = Field(None, description="预算")
    age: Optional[int] = Field(None, description="年龄")


class FaqCreate(BaseModel):
    question: str
    answer: str
    category: Optional[str] = None
    keywords: Optional[str] = None
    sort: int = 0
