from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.models.crm_lead import CrmLead, CrmFollowRecord, CrmLeadTag
from app.models.sys_user import SysUser
from app.schemas.crm import LeadCreate, LeadUpdate, LeadAiCreate, LeadStatusUpdate, FollowRecordCreate, Nl2SqlQuery, LeadTagCreate
from app.schemas.common import Response
from app.core.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

router = APIRouter(prefix="/crm", tags=["CRM客户管理"])


def can_view_all_leads(user: SysUser) -> bool:
    return user.user_type == "ADMIN" or user.employee_role in ("admin", "manager")


@router.get("/leads", response_model=Response)
def list_leads(page: int = 1, page_size: int = 20, keyword: Optional[str] = None,
               status: Optional[str] = None, target_country: Optional[str] = None,
               owner_id: Optional[int] = None, start_date: Optional[str] = None,
               end_date: Optional[str] = None, db: Session = Depends(get_db),
               uid: int = Depends(require_permissions("crm:lead:list"))):
    user = db.query(SysUser).filter(SysUser.id == uid).first()
    q = db.query(CrmLead).filter(CrmLead.is_deleted == 0)
    if not can_view_all_leads(user) if user else True:
        q = q.filter(CrmLead.owner_employee_id == uid)
    if keyword:
        q = q.filter((CrmLead.customer_name.like(f"%{keyword}%")) | (CrmLead.phone.like(f"%{keyword}%")))
    if status:
        q = q.filter(CrmLead.status == status)
    if target_country:
        q = q.filter(CrmLead.target_country == target_country)
    if owner_id:
        q = q.filter(CrmLead.owner_employee_id == owner_id)
    total = q.count()
    leads = q.order_by(CrmLead.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": l.id, "customer_name": l.customer_name, "phone": l.phone, "email": l.email,
        "education": l.education, "target_country": l.target_country, "target_project": l.target_project,
        "source": l.source, "status": l.status, "lead_score": l.lead_score,
        "next_follow_time": l.next_follow_time.isoformat() if l.next_follow_time else None,
        "create_time": l.create_time.isoformat() if l.create_time else None,
    } for l in leads]})


@router.get("/leads/stats", response_model=Response)
def lead_stats(mine: bool = Query(False), db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    user = db.query(SysUser).filter(SysUser.id == uid).first()
    q = db.query(CrmLead).filter(CrmLead.is_deleted == 0)
    if mine:
        q = q.filter(CrmLead.owner_employee_id == uid)
    elif not (user and can_view_all_leads(user)):
        q = q.filter(CrmLead.owner_employee_id == uid)
    total = q.count()
    has_contact = q.filter(
        ((CrmLead.phone.isnot(None)) & (CrmLead.phone != ''))
        | ((CrmLead.wechat.isnot(None)) & (CrmLead.wechat != ''))
    ).count()
    status_rows = q.with_entities(CrmLead.status, func.count(CrmLead.id).label("cnt")).group_by(CrmLead.status).all()
    by_status = {r.status: r.cnt for r in status_rows}
    today = datetime.utcnow().date()
    start = today - timedelta(days=30)
    daily_new = q.with_entities(
        func.date(CrmLead.create_time).label("d"),
        func.count(CrmLead.id).label("cnt"),
    ).filter(CrmLead.create_time >= start).group_by(func.date(CrmLead.create_time)).all()
    daily_signed = q.filter(CrmLead.status == "已签约").with_entities(
        func.date(CrmLead.create_time).label("d"),
        func.count(CrmLead.id).label("cnt"),
    ).filter(CrmLead.create_time >= start).group_by(func.date(CrmLead.create_time)).all()
    new_map = {str(r.d): r.cnt for r in daily_new}
    signed_map = {str(r.d): r.cnt for r in daily_signed}
    daily_trend = []
    for i in range(31):
        ds = str(start + timedelta(days=i))
        daily_trend.append({"date": ds, "new": new_map.get(ds, 0), "signed": signed_map.get(ds, 0)})
    return Response(data={"total": total, "has_contact": has_contact, "by_status": by_status, "daily_trend": daily_trend})


@router.get("/leads/{lead_id}", response_model=Response)
def get_lead(lead_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    user = db.query(SysUser).filter(SysUser.id == uid).first()
    lead = db.query(CrmLead).filter(CrmLead.id == lead_id, CrmLead.is_deleted == 0).first()
    if not lead:
        raise HTTPException(status_code=404, detail="客户不存在")
    if not can_view_all_leads(user) if user else False:
        if lead.owner_employee_id != uid:
            raise HTTPException(status_code=403, detail="无权查看此客户")
    return Response(data={
        "id": lead.id, "customer_name": lead.customer_name, "phone": lead.phone,
        "email": lead.email, "wechat": lead.wechat, "gender": lead.gender,
        "age": lead.age, "education": lead.education, "target_country": lead.target_country,
        "target_project": lead.target_project, "budget_range": lead.budget_range,
        "background_info": lead.background_info, "source": lead.source,
        "status": lead.status, "lead_score": lead.lead_score,
        "next_follow_time": lead.next_follow_time.isoformat() if lead.next_follow_time else None,
        "create_time": lead.create_time.isoformat() if lead.create_time else None,
    })


@router.post("/leads", response_model=Response)
def create_lead(req: LeadCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    lead = CrmLead(**req.model_dump(), owner_employee_id=uid, status="新增意向")
    db.add(lead)
    db.commit()
    return Response(data={"id": lead.id}, message="创建成功")


@router.post("/leads/ai-create", response_model=Response)
def ai_create_lead(req: LeadAiCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    import json
    prompt = (
        "你是一个客户信息提取助手。从以下自然语言描述中提取客户关键信息，"
        "返回JSON格式，字段包括：customer_name, phone, education, target_country, "
        "target_project, age, background_info。如果某字段信息不足，设为null。\n"
        "只返回JSON，不要其他内容。\n\n"
        f"客户描述：{req.content}"
    )
    try:
        llm = get_llm(temperature=0.1)
        messages = [SystemMessage(content="你是一个信息提取助手，只返回JSON。"),
                    HumanMessage(content=prompt)]
        resp = llm.invoke(messages)
        info = json.loads(resp.content.strip().removeprefix("```json").removesuffix("```").strip())
    except Exception:
        info = {"customer_name": req.content[:10], "phone": None}

    lead = CrmLead(
        customer_name=info.get("customer_name") or req.content[:10],
        phone=info.get("phone") or "待补充",
        education=info.get("education"),
        target_country=info.get("target_country"),
        target_project=info.get("target_project"),
        age=info.get("age"),
        background_info=req.content,
        owner_employee_id=uid,
        status="新增意向",
    )
    db.add(lead)
    db.commit()
    return Response(data={
        "lead_id": lead.id,
        "extracted_info": {k: v for k, v in info.items() if v},
        "confidence": 0.85,
    }, message="AI录入成功")


@router.put("/leads/{lead_id}", response_model=Response)
def update_lead(lead_id: int, req: LeadUpdate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    lead = db.query(CrmLead).filter(CrmLead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="客户不存在")
    for k, v in req.model_dump(exclude_none=True).items():
        setattr(lead, k, v)
    db.commit()
    return Response(message="更新成功")


@router.put("/leads/{lead_id}/status", response_model=Response)
def update_lead_status(lead_id: int, req: LeadStatusUpdate, db: Session = Depends(get_db),
                       uid: int = Depends(require_permissions("crm:lead:list"))):
    lead = db.query(CrmLead).filter(CrmLead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="客户不存在")
    lead.status = req.status
    db.commit()
    return Response(message="状态更新成功")


@router.delete("/leads/{lead_id}", response_model=Response)
def delete_lead(lead_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    lead = db.query(CrmLead).filter(CrmLead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="客户不存在")
    lead.is_deleted = 1
    db.commit()
    return Response(message="删除成功")


# --- 跟进记录 ---
@router.get("/leads/{lead_id}/follow-records", response_model=Response)
def list_follow_records(lead_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    records = db.query(CrmFollowRecord).filter(CrmFollowRecord.lead_id == lead_id).order_by(
        CrmFollowRecord.create_time.desc()).all()
    return Response(data=[{
        "id": r.id, "follow_type": r.follow_type, "content": r.content,
        "next_follow_time": r.next_follow_time.isoformat() if r.next_follow_time else None,
        "next_follow_content": r.next_follow_content,
        "create_by": r.create_by, "create_time": r.create_time.isoformat() if r.create_time else None,
    } for r in records])


@router.post("/leads/{lead_id}/follow-records", response_model=Response)
def create_follow_record(lead_id: int, req: FollowRecordCreate, db: Session = Depends(get_db),
                         uid: int = Depends(require_permissions("crm:lead:list"))):
    record = CrmFollowRecord(lead_id=lead_id, **req.model_dump(), create_by=uid)
    db.add(record)
    db.commit()
    return Response(data={"id": record.id}, message="创建成功")


# --- 客户标签 ---
@router.get("/leads/{lead_id}/tags", response_model=Response)
def list_lead_tags(lead_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    tags = db.query(CrmLeadTag).filter(CrmLeadTag.lead_id == lead_id).order_by(CrmLeadTag.create_time.desc()).all()
    return Response(data=[{"id": t.id, "tag_name": t.tag_name, "create_time": t.create_time.isoformat() if t.create_time else None} for t in tags])


@router.post("/leads/{lead_id}/tags", response_model=Response)
def add_lead_tag(lead_id: int, req: LeadTagCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    existing = db.query(CrmLeadTag).filter(CrmLeadTag.lead_id == lead_id, CrmLeadTag.tag_name == req.tag_name).first()
    if existing:
        raise HTTPException(status_code=409, detail="标签已存在")
    tag = CrmLeadTag(lead_id=lead_id, tag_name=req.tag_name)
    db.add(tag)
    db.commit()
    return Response(data={"id": tag.id}, message="标签添加成功")


@router.delete("/leads/{lead_id}/tags/{tag_id}", response_model=Response)
def remove_lead_tag(lead_id: int, tag_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    tag = db.query(CrmLeadTag).filter(CrmLeadTag.id == tag_id, CrmLeadTag.lead_id == lead_id).first()
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    db.delete(tag)
    db.commit()
    return Response(message="标签已删除")


# --- NL2SQL ---
@router.post("/leads/nl2sql", response_model=Response)
def nl2sql_query(req: Nl2SqlQuery, db: Session = Depends(get_db), uid: int = Depends(require_permissions("crm:lead:list"))):
    from app.services.nl2sql import nl2sql_query as run_nl2sql
    data = run_nl2sql(req.query, db, uid)
    return Response(data=data)
