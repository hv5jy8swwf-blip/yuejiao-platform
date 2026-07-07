from pydantic import BaseModel
from typing import Optional


class ProfileUpdate(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    gender: Optional[str] = None
    bio: Optional[str] = None


class FriendRequest(BaseModel):
    friend_id: int
    remark: Optional[str] = None


class PostCreate(BaseModel):
    title: str
    content: str
    category: str = "闲聊"
    tags: Optional[str] = None


class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    status: Optional[str] = None


class CommentCreate(BaseModel):
    content: str
    parent_id: Optional[int] = None


class MessageSend(BaseModel):
    receiver_id: int
    content: str


class FeedCreate(BaseModel):
    content: str
    images: Optional[list[str]] = None
