from pydantic import BaseModel
from typing import Optional, Any, List
from datetime import datetime


class Response(BaseModel):
    code: int = 200
    message: str = "success"
    data: Any = None
    timestamp: Optional[int] = None

    class Config:
        from_attributes = True


class PageParams(BaseModel):
    page: int = 1
    page_size: int = 20


class PageData(BaseModel):
    total: int
    page: int
    page_size: int
    list: List[Any]


class PageResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: PageData
    timestamp: Optional[int] = None
