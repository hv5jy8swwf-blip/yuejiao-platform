from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func as sqlfunc
from typing import Optional

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.models.event_models import EventLecture, EventRegistration, CourseProject
from app.models.sys_user import SysUser
from app.schemas.chat import EventCreate, EventRegister, ProjectRecommend
from app.schemas.common import Response
from app.core.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage
import json

router = APIRouter(tags=["活动与课程"])


def _count_registrations(db: Session, event_id: int) -> int:
    return db.query(sqlfunc.count(EventRegistration.id)).filter(
        EventRegistration.event_id == event_id,
        EventRegistration.status != "已取消",
    ).scalar() or 0


# --- 活动管理 ---
@router.get("/events", response_model=Response)
def list_events(page: int = 1, page_size: int = 20, event_type: Optional[str] = None,
                category: Optional[str] = None, status: Optional[str] = None,
                start_date: Optional[str] = None, end_date: Optional[str] = None,
                db: Session = Depends(get_db)):
    q = db.query(EventLecture).filter(EventLecture.is_deleted == 0)
    if event_type:
        q = q.filter(EventLecture.event_type == event_type)
    if category:
        q = q.filter(EventLecture.category == category)
    if status:
        q = q.filter(EventLecture.status == status)
    total = q.count()
    events = q.order_by(EventLecture.start_time).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": e.id, "event_name": e.event_name, "event_type": e.event_type,
        "category": e.category, "start_time": e.start_time.isoformat() if e.start_time else None,
        "end_time": e.end_time.isoformat() if e.end_time else None,
        "location": e.location, "speaker": e.speaker,
        "max_participants": e.max_participants, "current_participants": _count_registrations(db, e.id),
        "status": e.status, "description": e.description,
        "cover_image": e.cover_image,
    } for e in events]})


@router.get("/events/{event_id}", response_model=Response)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(EventLecture).filter(EventLecture.id == event_id, EventLecture.is_deleted == 0).first()
    if not event:
        raise HTTPException(status_code=404, detail="活动不存在")
    return Response(data={
        "id": event.id, "event_name": event.event_name, "event_type": event.event_type,
        "category": event.category, "start_time": event.start_time.isoformat() if event.start_time else None,
        "end_time": event.end_time.isoformat() if event.end_time else None,
        "location": event.location, "description": event.description, "speaker": event.speaker,
        "cover_image": event.cover_image, "max_participants": event.max_participants,
        "current_participants": _count_registrations(db, event.id), "status": event.status,
    })


@router.post("/events", response_model=Response)
def create_event(req: EventCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("event:list"))):
    event = EventLecture(**req.model_dump(), create_by=uid)
    db.add(event)
    db.commit()
    return Response(data={"id": event.id}, message="创建成功")


@router.put("/events/{event_id}", response_model=Response)
def update_event(event_id: int, req: EventCreate, db: Session = Depends(get_db),
                 uid: int = Depends(require_permissions("event:list"))):
    event = db.query(EventLecture).filter(EventLecture.id == event_id, EventLecture.is_deleted == 0).first()
    if not event:
        raise HTTPException(status_code=404, detail="活动不存在")
    for key, val in req.model_dump().items():
        setattr(event, key, val)
    db.commit()
    return Response(message="更新成功")


@router.delete("/events/{event_id}", response_model=Response)
def delete_event(event_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("event:list"))):
    event = db.query(EventLecture).filter(EventLecture.id == event_id, EventLecture.is_deleted == 0).first()
    if not event:
        raise HTTPException(status_code=404, detail="活动不存在")
    event.is_deleted = 1
    db.commit()
    return Response(message="删除成功")


@router.get("/events/registrations/all", response_model=Response)
def list_all_registrations(page: int = 1, page_size: int = 20,
                            keyword: Optional[str] = None,
                            db: Session = Depends(get_db), uid: int = Depends(require_permissions("event:registration:list"))):
    q = db.query(EventRegistration)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(EventRegistration.customer_name.like(like) | EventRegistration.phone.like(like))
    total = q.count()
    rows = q.order_by(EventRegistration.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    event_ids = list(set(r.event_id for r in rows))
    events = {e.id: e.event_name for e in db.query(EventLecture).filter(EventLecture.id.in_(event_ids)).all()} if event_ids else {}
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": r.id, "event_name": events.get(r.event_id, ""),
        "customer_name": r.customer_name, "phone": r.phone,
        "email": r.email, "wechat": r.wechat,
        "remark": r.remark, "status": r.status,
        "create_time": r.create_time.isoformat() if r.create_time else None,
    } for r in rows]})


@router.get("/events/{event_id}/registrations", response_model=Response)
def list_registrations(event_id: int, page: int = 1, page_size: int = 20,
                        db: Session = Depends(get_db), uid: int = Depends(require_permissions("event:registration:list"))):
    q = db.query(EventRegistration).filter(EventRegistration.event_id == event_id)
    total = q.count()
    regs = q.order_by(EventRegistration.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": r.id, "customer_name": r.customer_name, "phone": r.phone,
        "email": r.email, "wechat": r.wechat, "remark": r.remark,
        "status": r.status, "create_time": r.create_time.isoformat() if r.create_time else None,
    } for r in regs]})


@router.post("/events/{event_id}/register", response_model=Response)
def register_event(event_id: int, req: EventRegister, db: Session = Depends(get_db),
                   uid: int = Depends(require_user_id)):
    event = db.query(EventLecture).filter(EventLecture.id == event_id, EventLecture.is_deleted == 0).first()
    if not event:
        raise HTTPException(status_code=404, detail="活动不存在")
    if event.status == "已结束" or event.status == "已取消":
        raise HTTPException(status_code=400, detail="活动已结束或已取消")
    if event.max_participants and _count_registrations(db, event_id) >= event.max_participants:
        raise HTTPException(status_code=400, detail="活动名额已满")

    existing = db.query(EventRegistration).filter(
        EventRegistration.event_id == event_id,
        EventRegistration.user_id == uid,
        EventRegistration.status != "已取消",
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="您已报名此活动")

    user = db.query(SysUser).filter(SysUser.id == uid).first()
    if not req.customer_name and user and user.real_name:
        req.customer_name = user.real_name
    if not req.phone and user and user.phone:
        req.phone = user.phone

    reg = EventRegistration(event_id=event_id, user_id=uid, **req.model_dump())
    db.add(reg)
    db.commit()
    if req.email:
        from app.utils.email import EmailService
        EmailService.send_registration_confirmation(req.email, event.event_name, req.customer_name or "用户")
    return Response(data={"registration_id": reg.id, "event_name": event.event_name, "status": "已报名"}, message="报名成功")


@router.post("/events/registrations/{reg_id}/cancel", response_model=Response)
def cancel_registration(reg_id: int, db: Session = Depends(get_db)):
    reg = db.query(EventRegistration).filter(EventRegistration.id == reg_id).first()
    if not reg:
        raise HTTPException(status_code=404, detail="报名记录不存在")
    if reg.status == "已取消":
        raise HTTPException(status_code=400, detail="该报名已取消")
    reg.status = "已取消"
    db.commit()
    return Response(message="取消成功")


@router.get("/students/me/registrations", response_model=Response)
def my_registrations(page: int = 1, page_size: int = 20, db: Session = Depends(get_db),
                     uid: int = Depends(require_user_id)):
    q = db.query(EventRegistration).filter(EventRegistration.user_id == uid)
    total = q.count()
    rows = q.order_by(EventRegistration.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    event_ids = list(set(r.event_id for r in rows))
    events = {e.id: {"event_name": e.event_name, "start_time": e.start_time.isoformat() if e.start_time else None,
                      "location": e.location}
              for e in db.query(EventLecture).filter(EventLecture.id.in_(event_ids)).all()} if event_ids else {}
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": r.id, "event_id": r.event_id, "event_name": events.get(r.event_id, {}).get("event_name", ""),
        "start_time": events.get(r.event_id, {}).get("start_time"),
        "location": events.get(r.event_id, {}).get("location"),
        "customer_name": r.customer_name, "phone": r.phone,
        "status": r.status,
        "create_time": r.create_time.isoformat() if r.create_time else None,
    } for r in rows]})


# --- 课程项目 ---
@router.get("/course-projects", response_model=Response)
def list_projects(category: Optional[str] = None, country: Optional[str] = None,
                  keyword: Optional[str] = None, db: Session = Depends(get_db)):
    q = db.query(CourseProject).filter(CourseProject.is_deleted == 0, CourseProject.status == "正常")
    if category:
        q = q.filter(CourseProject.category == category)
    if country:
        q = q.filter(CourseProject.country == country)
    if keyword:
        q = q.filter(CourseProject.project_name.like(f"%{keyword}%"))
    projects = q.order_by(CourseProject.sort).all()
    return Response(data=[{
        "id": p.id, "project_name": p.project_name, "project_code": p.project_code,
        "category": p.category, "country": p.country, "duration": p.duration,
        "price": float(p.price) if p.price else None,
        "target_audience": p.target_audience, "description": p.description,
        "features": p.features, "cover_image": p.cover_image,
    } for p in projects])


@router.get("/course-projects/{project_id}", response_model=Response)
def get_project(project_id: int, db: Session = Depends(get_db)):
    p = db.query(CourseProject).filter(CourseProject.id == project_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="项目不存在")
    return Response(data={
        "id": p.id, "project_name": p.project_name, "category": p.category,
        "country": p.country, "duration": p.duration,
        "price": float(p.price) if p.price else None,
        "target_audience": p.target_audience, "description": p.description,
        "features": p.features,
    })


@router.post("/course-projects/recommend", response_model=Response)
def recommend_projects(req: ProjectRecommend, db: Session = Depends(get_db)):
    q = db.query(CourseProject).filter(CourseProject.is_deleted == 0, CourseProject.status == "正常")
    if req.target_country:
        q = q.filter(CourseProject.country == req.target_country)
    projects = q.order_by(CourseProject.sort).all()
    if not projects:
        return Response(data={"recommendations": []})

    project_descs = "\n\n".join(
        f"项目ID {p.id}: {p.project_name}\n"
        f"  类别: {p.category} | 国家: {p.country} | 学制: {p.duration}\n"
        f"  价格: {p.price} | 适合人群: {p.target_audience}\n"
        f"  描述: {p.description[:200]}"
        for p in projects
    )

    prompt = (
        f"用户信息：学历={req.education}，意向国家={req.target_country or '不限'}，"
        f"预算={req.budget or '不限'}，年龄={req.age or '不限'}\n\n"
        f"可推荐项目列表：\n{project_descr}\n\n"
        "请分析每个项目与用户的匹配程度，返回JSON数组：\n"
        "[{\"project_id\": 数字, \"match_score\": 0-100整数, \"match_reason\": \"理由\"}]\n"
        "按匹配度从高到低排序，最多推荐5个。只返回JSON数组。"
    )
    try:
        llm = get_llm(temperature=0.3)
        msgs = [SystemMessage(content="你是留学项目推荐专家。"), HumanMessage(content=prompt)]
        resp = llm.invoke(msgs)
        scores = json.loads(resp.content.strip().removeprefix("```json").removesuffix("```").strip())
    except Exception:
        scores = [{"project_id": p.id, "match_score": 50, "match_reason": "基础匹配"} for p in projects[:3]]

    id_map = {p.id: p for p in projects}
    recommendations = [{
        "project_id": s["project_id"],
        "project_name": id_map[s["project_id"]].project_name,
        "match_score": s["match_score"],
        "match_reason": s.get("match_reason", ""),
        "project": {
            "category": id_map[s["project_id"]].category,
            "country": id_map[s["project_id"]].country,
            "duration": id_map[s["project_id"]].duration,
            "price": float(id_map[s["project_id"]].price) if id_map[s["project_id"]].price else None,
            "description": id_map[s["project_id"]].description,
        }
    } for s in scores if s["project_id"] in id_map]
    return Response(data={"recommendations": recommendations})
