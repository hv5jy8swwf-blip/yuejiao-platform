from pydantic import BaseModel, Field
from typing import Optional


class JudgeTaskCreate(BaseModel):
    task_name: str
    source_type: str = Field(..., pattern=r"^(text|pdf|excel)$")
    content: Optional[str] = None


class JudgeSingle(BaseModel):
    content: str = Field(..., description="客户信息文本")
