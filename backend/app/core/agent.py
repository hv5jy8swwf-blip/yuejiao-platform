from dataclasses import dataclass, field
from typing import List, Optional
from sqlalchemy.orm import Session
from functools import lru_cache

from app.db.base import SessionLocal
from app.models.sys_agent import SysAgent


@dataclass
class AgentConfig:
    agent_id: str
    name: str
    icon: str
    gradient: str
    welcome_message: str
    description: str
    system_prompt: str
    allowed_categories: List[str] = field(default_factory=list)
    auto_analyze_psych: bool = False


_agent_cache: dict[str, AgentConfig] = {}
_mapping_cache: dict[str, list[str]] = {}


def _build_cache():
    global _agent_cache, _mapping_cache
    try:
        db = SessionLocal()
        rows = db.query(SysAgent).filter(SysAgent.status == "正常").order_by(SysAgent.sort).all()
        _agent_cache = {
            r.agent_id: AgentConfig(
                agent_id=r.agent_id, name=r.name, icon=r.icon or "🤖",
                gradient=r.gradient or "#06B6D4,#8B5CF6",
                welcome_message=r.welcome_message or "",
                description=r.description or "",
                system_prompt=r.system_prompt or "",
                allowed_categories=r.allowed_categories or [],
                auto_analyze_psych=bool(r.auto_analyze_psych),
            )
            for r in rows
        }
        db.close()
    except Exception:
        _agent_cache = {}


def refresh_agent_cache():
    _build_cache()


def get_agent(agent_id: str) -> AgentConfig:
    if not _agent_cache:
        _build_cache()
    return _agent_cache.get(agent_id) or AgentConfig(
        agent_id=agent_id, name=agent_id, icon="🤖", gradient="#06B6D4,#8B5CF6",
        welcome_message="", description="", system_prompt="", allowed_categories=[],
        auto_analyze_psych=False,
    )


def get_all_agents() -> list[AgentConfig]:
    if not _agent_cache:
        _build_cache()
    return list(_agent_cache.values())


def get_agent_for_user(user_type: str, employee_role: Optional[str] = None) -> AgentConfig:
    mapping = {
        "ADMIN": "admin_assistant",
        "STUDENT": "student_assistant",
        "VISITOR": "customer_service",
        "GUEST": "customer_service",
    }
    if user_type == "EMPLOYEE":
        agent_id = "enterprise_assistant" if employee_role in ("admin", "manager") else "employee_assistant"
    else:
        agent_id = mapping.get(user_type, "customer_service")
    return get_agent(agent_id)


def get_available_agents(user_type: str, employee_role: Optional[str] = None) -> list[AgentConfig]:
    primary = get_agent_for_user(user_type, employee_role)
    seen = {primary.agent_id}
    agents = [primary]
    extras = []
    if user_type in ("ADMIN", "EMPLOYEE"):
        extras = ["customer_service", "lead_judge"]
    for aid in extras:
        a = get_agent(aid)
        if a.agent_id not in seen:
            agents.append(a)
            seen.add(a.agent_id)
    return agents
