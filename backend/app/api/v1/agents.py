from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.core.agent import get_all_agents, get_agent, refresh_agent_cache
from app.models.sys_agent import SysAgent
from app.schemas.agent import AgentCreate, AgentUpdate
from app.schemas.common import Response

router = APIRouter(tags=["Agent管理"])


@router.get("/agents/all", response_model=Response)
def list_all_agents(db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:agent:list"))):
    rows = db.query(SysAgent).order_by(SysAgent.sort).all()
    return Response(data=[{
        "id": r.id, "agent_id": r.agent_id, "name": r.name,
        "icon": r.icon or "🤖", "gradient": r.gradient or "#06B6D4,#8B5CF6",
        "welcome_message": r.welcome_message, "description": r.description,
        "system_prompt": r.system_prompt, "allowed_categories": r.allowed_categories,
        "status": r.status, "sort": r.sort,
    } for r in rows])


@router.get("/agents/{agent_id}", response_model=Response)
def get_agent_detail(agent_id: str, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:agent:list"))):
    row = db.query(SysAgent).filter(SysAgent.agent_id == agent_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Agent不存在")
    return Response(data={
        "id": row.id, "agent_id": row.agent_id, "name": row.name,
        "icon": row.icon or "🤖", "gradient": row.gradient or "#06B6D4,#8B5CF6",
        "welcome_message": row.welcome_message, "description": row.description,
        "system_prompt": row.system_prompt, "allowed_categories": row.allowed_categories,
        "status": row.status, "sort": row.sort,
    })


@router.post("/agents", response_model=Response)
def create_agent(req: AgentCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:agent:list"))):
    existing = db.query(SysAgent).filter(SysAgent.agent_id == req.agent_id).first()
    if existing:
        raise HTTPException(status_code=409, detail="agent_id已存在")
    agent = SysAgent(**req.model_dump())
    db.add(agent)
    db.commit()
    refresh_agent_cache()
    return Response(data={"id": agent.id}, message="创建成功")


@router.put("/agents/{agent_id}", response_model=Response)
def update_agent(agent_id: str, req: AgentUpdate, db: Session = Depends(get_db),
                 uid: int = Depends(require_permissions("system:agent:list"))):
    row = db.query(SysAgent).filter(SysAgent.agent_id == agent_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Agent不存在")
    for key, val in req.model_dump(exclude_none=True).items():
        setattr(row, key, val)
    db.commit()
    refresh_agent_cache()
    return Response(message="更新成功")


@router.delete("/agents/{agent_id}", response_model=Response)
def delete_agent(agent_id: str, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:agent:list"))):
    row = db.query(SysAgent).filter(SysAgent.agent_id == agent_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Agent不存在")
    db.delete(row)
    db.commit()
    refresh_agent_cache()
    return Response(message="删除成功")
