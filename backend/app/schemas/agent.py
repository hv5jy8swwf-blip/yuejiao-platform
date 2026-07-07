from pydantic import BaseModel
from typing import Optional, List


class AgentCreate(BaseModel):
    agent_id: str
    name: str
    icon: str = "🤖"
    gradient: str = "#06B6D4,#8B5CF6"
    welcome_message: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    allowed_categories: Optional[List[str]] = None
    status: str = "正常"
    sort: int = 0
    auto_analyze_psych: bool = False


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    gradient: Optional[str] = None
    welcome_message: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    allowed_categories: Optional[List[str]] = None
    status: Optional[str] = None
    sort: Optional[int] = None
    auto_analyze_psych: Optional[bool] = None
