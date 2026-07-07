from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.models.student_models import (
    Student, StudentAdminService, StudentPsychProfile, StudentPsychAlert,
    StudentFeedbackTicket, StudentScore, AcademicCalendar, ApplicationProgress
)
from app.models.sys_user import SysUser
from app.models.sys_role import SysRole, SysUserRole
from app.schemas.student import LeaveRequest, LeaveApprove, FeedbackCreate, FeedbackHandle, FeedbackRate, EmotionFeedbackCreate, SelfAssessment, EmotionAnalysisRequest, StudentCreate, StudentUpdate
from app.schemas.employee import ScoreCreate
from app.schemas.common import Response

router = APIRouter(tags=["学生智能助手"])


def is_employee_or_admin(db: Session, uid: int) -> bool:
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    if not user:
        return False
    return user.user_type in ("EMPLOYEE", "ADMIN")


def can_view_all_students(user: SysUser) -> bool:
    return user.user_type == "ADMIN" or user.employee_role in ("admin", "manager")


def get_visible_student_ids(db: Session, user: SysUser) -> Optional[list[int]]:
    if can_view_all_students(user):
        return None
    return [s.id for s in db.query(Student.id).filter(
        Student.is_deleted == 0, Student.class_teacher_id == user.id
    ).all()]


def get_student_id_by_user(user_id: int, db: Session) -> int:
    student = db.query(Student).filter(Student.user_id == user_id, Student.is_deleted == 0).first()
    if not student:
        raise HTTPException(status_code=404, detail="未找到学生信息")
    return student.id


# --- 学生列表 ---
@router.get("/student/list", response_model=Response)
def list_students(page: int = 1, page_size: int = 20, keyword: Optional[str] = None,
                  status: Optional[str] = None, target_country: Optional[str] = None,
                  db: Session = Depends(get_db), uid: int = Depends(require_permissions("student:list"))):
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    q = db.query(Student, SysUser.real_name.label('class_teacher_name')).outerjoin(
        SysUser, Student.class_teacher_id == SysUser.id
    ).filter(Student.is_deleted == 0)
    if not can_view_all_students(user) if user else True:
        q = q.filter(Student.class_teacher_id == uid)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(
            Student.student_no.like(like) | Student.real_name.like(like) | Student.phone.like(like)
        )
    if status:
        q = q.filter(Student.status == status)
    if target_country:
        q = q.filter(Student.target_country == target_country)
    total = q.count()
    rows = q.order_by(Student.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={
        "total": total, "page": page, "page_size": page_size, "list": [{
            "id": r[0].id, "student_no": r[0].student_no, "real_name": r[0].real_name,
            "gender": r[0].gender, "phone": r[0].phone, "education": r[0].education,
            "target_country": r[0].target_country, "project_type": r[0].project_type,
            "status": r[0].status,
            "class_teacher_name": r[1],
            "enrollment_date": r[0].enrollment_date.isoformat() if r[0].enrollment_date else None,
        } for r in rows]
    })


# --- 学生信息 ---
@router.get("/student/me", response_model=Response)
def get_student_me(db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    student = db.query(Student).filter(Student.user_id == uid, Student.is_deleted == 0).first()
    if not student:
        raise HTTPException(status_code=404, detail="未找到学生信息")
    return Response(data={
        "id": student.id, "student_no": student.student_no, "real_name": student.real_name,
        "gender": student.gender, "phone": student.phone, "email": student.email,
        "education": student.education, "target_country": student.target_country,
        "project_type": student.project_type, "status": student.status,
        "enrollment_date": student.enrollment_date.isoformat() if student.enrollment_date else None,
        "expected_graduation_date": student.expected_graduation_date.isoformat() if student.expected_graduation_date else None,
    })


# --- 行政服务（请假） ---
@router.post("/student/admin-services/leave", response_model=Response)
def submit_leave(req: LeaveRequest, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    sid = get_student_id_by_user(uid, db)
    service = StudentAdminService(
        student_id=sid, service_type="leave", title=req.title, reason=req.reason,
        start_time=req.start_time, end_time=req.end_time, annex=req.annex,
        status="待审批",
    )
    db.add(service)
    db.commit()
    return Response(data={"id": service.id}, message="请假申请已提交")


@router.get("/student/admin-services", response_model=Response)
def list_admin_services(all: bool = Query(False), student_id: Optional[int] = None,
                        db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    q = db.query(StudentAdminService)
    if all:
        if not is_employee_or_admin(db, uid):
            raise HTTPException(status_code=403, detail="无权限查看全部申请")
        user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
        visible_ids = get_visible_student_ids(db, user) if user else None
        if visible_ids is not None:
            q = q.filter(StudentAdminService.student_id.in_(visible_ids))
        if student_id:
            q = q.filter(StudentAdminService.student_id == student_id)
    else:
        sid = get_student_id_by_user(uid, db)
        q = q.filter(StudentAdminService.student_id == sid)
    services = q.order_by(StudentAdminService.create_time.desc()).all()
    return Response(data=[{
        "id": s.id, "service_type": s.service_type, "title": s.title,
        "start_time": s.start_time.isoformat() if s.start_time else None,
        "end_time": s.end_time.isoformat() if s.end_time else None,
        "reason": s.reason, "status": s.status,
        "approve_comment": s.approve_comment,
        "create_time": s.create_time.isoformat() if s.create_time else None,
    } for s in services])


@router.put("/student/admin-services/{service_id}/approve", response_model=Response)
def approve_service(service_id: int, req: LeaveApprove, db: Session = Depends(get_db),
                    uid: int = Depends(require_user_id)):
    service = db.query(StudentAdminService).filter(StudentAdminService.id == service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="申请不存在")
    service.status = "已通过" if req.status == "approved" else "已驳回"
    service.approve_comment = req.comment
    service.approver_id = uid
    import datetime
    service.approve_time = datetime.datetime.now()
    db.commit()
    student = db.query(Student).filter(Student.id == service.student_id).first()
    if student:
        user = db.query(SysUser).filter(SysUser.id == student.user_id).first()
        if user and user.email:
            from app.utils.email import EmailService
            EmailService.send_leave_notification(user.email, student.real_name, service.status, req.comment)
    return Response(message="审批完成")


# --- 心理关怀 ---
@router.get("/student/psych/profile", response_model=Response)
def get_psych_profile(student_id: Optional[int] = None, db: Session = Depends(get_db),
                       uid: int = Depends(require_user_id)):
    if student_id and is_employee_or_admin(db, uid):
        user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
        if user:
            visible_ids = get_visible_student_ids(db, user)
            if visible_ids is not None and student_id not in visible_ids:
                raise HTTPException(status_code=403, detail="无权查看该学生信息")
        sid = student_id
    else:
        sid = get_student_id_by_user(uid, db)
    profile = db.query(StudentPsychProfile).filter(StudentPsychProfile.student_id == sid).first()
    if not profile:
        return Response(data={"emotion_score": 0, "risk_level": "正常", "emotion_history": [], "total_interaction_count": 0, "latest_emotion_tag": None})
    return Response(data={
        "latest_emotion_tag": profile.latest_emotion_tag, "emotion_score": profile.emotion_score,
        "risk_level": profile.risk_level, "emotion_history": profile.emotion_history,
        "total_interaction_count": profile.total_interaction_count,
    })


@router.get("/student/psych/alerts", response_model=Response)
def list_psych_alerts(db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    q = db.query(StudentPsychAlert)
    if user and user.user_type != "STUDENT":
        visible_ids = get_visible_student_ids(db, user) if user else None
        if visible_ids is not None:
            q = q.filter(StudentPsychAlert.student_id.in_(visible_ids))
    alerts = q.order_by(StudentPsychAlert.create_time.desc()).all()
    return Response(data=[{
        "id": a.id, "student_id": a.student_id, "risk_level": a.risk_level,
        "trigger_reason": a.trigger_reason, "status": a.status,
        "create_time": a.create_time.isoformat() if a.create_time else None,
    } for a in alerts])


@router.put("/student/psych/alerts/{alert_id}/handle", response_model=Response)
def handle_psych_alert(alert_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    alert = db.query(StudentPsychAlert).filter(StudentPsychAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="预警不存在")
    alert.status = "跟进中"
    alert.teacher_id = uid
    db.commit()
    return Response(message="处理成功")


# --- 售后反馈 ---
@router.post("/student/feedback", response_model=Response)
def submit_feedback(req: FeedbackCreate, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    sid = get_student_id_by_user(uid, db)
    ticket = StudentFeedbackTicket(
        student_id=sid, category=req.category, priority=req.priority,
        title=req.title, content=req.content, ai_summary=f"AI摘要: {req.title}",
        status="待处理",
    )
    db.add(ticket)
    db.commit()
    return Response(data={"id": ticket.id}, message="反馈已提交")


@router.get("/student/feedback", response_model=Response)
def list_feedback(all: bool = Query(False), student_id: Optional[int] = None,
                  db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    q = db.query(StudentFeedbackTicket)
    if all:
        if not is_employee_or_admin(db, uid):
            raise HTTPException(status_code=403, detail="无权限查看全部反馈")
        user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
        visible_ids = get_visible_student_ids(db, user) if user else None
        if visible_ids is not None:
            q = q.filter(StudentFeedbackTicket.student_id.in_(visible_ids))
        if student_id:
            q = q.filter(StudentFeedbackTicket.student_id == student_id)
    else:
        sid = get_student_id_by_user(uid, db)
        q = q.filter(StudentFeedbackTicket.student_id == sid)
    tickets = q.order_by(StudentFeedbackTicket.create_time.desc()).all()
    return Response(data=[{
        "id": t.id, "category": t.category, "priority": t.priority,
        "title": t.title, "status": t.status, "ai_summary": t.ai_summary,
        "solution": t.solution, "satisfaction": t.satisfaction,
        "create_time": t.create_time.isoformat() if t.create_time else None,
    } for t in tickets])


@router.get("/student/feedback/{ticket_id}", response_model=Response)
def get_feedback(ticket_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    ticket = db.query(StudentFeedbackTicket).filter(StudentFeedbackTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="反馈不存在")
    return Response(data={
        "id": ticket.id, "category": ticket.category, "priority": ticket.priority,
        "title": ticket.title, "content": ticket.content, "status": ticket.status,
        "ai_summary": ticket.ai_summary, "solution": ticket.solution,
        "satisfaction": ticket.satisfaction,
    })


@router.put("/student/feedback/{ticket_id}/handle", response_model=Response)
def handle_feedback(ticket_id: int, req: FeedbackHandle, db: Session = Depends(get_db),
                    uid: int = Depends(require_user_id)):
    ticket = db.query(StudentFeedbackTicket).filter(StudentFeedbackTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="反馈不存在")
    ticket.solution = req.solution
    ticket.status = req.status
    ticket.handler_id = uid
    import datetime
    ticket.solve_time = datetime.datetime.now()
    db.commit()
    return Response(message="处理成功")


@router.post("/student/feedback/{ticket_id}/rate", response_model=Response)
def rate_feedback(ticket_id: int, req: FeedbackRate, db: Session = Depends(get_db),
                  uid: int = Depends(require_user_id)):
    ticket = db.query(StudentFeedbackTicket).filter(StudentFeedbackTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="反馈不存在")
    ticket.satisfaction = req.satisfaction
    db.commit()
    return Response(message="评价成功")


# --- 成绩管理 ---
@router.get("/student/scores", response_model=Response)
def list_scores(student_id: Optional[int] = None, db: Session = Depends(get_db),
                uid: int = Depends(require_user_id)):
    q = db.query(StudentScore)
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    if user and user.user_type != "STUDENT" and not can_view_all_students(user):
        visible_ids = get_visible_student_ids(db, user)
        if visible_ids is not None:
            q = q.filter(StudentScore.student_id.in_(visible_ids))
    if student_id:
        q = q.filter(StudentScore.student_id == student_id)
    scores = q.order_by(StudentScore.create_time.desc()).all()
    return Response(data=[{
        "id": s.id, "student_id": s.student_id, "course_name": s.course_name,
        "score": float(s.score), "grade_level": s.grade_level,
        "semester": s.semester, "exam_type": s.exam_type,
    } for s in scores])


@router.post("/student/scores", response_model=Response)
def create_score(req: ScoreCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("student:academic"))):
    score = StudentScore(**req.model_dump(), create_by=uid)
    db.add(score)
    db.commit()
    return Response(data={"id": score.id}, message="录入成功")


# --- 学业考务 ---
@router.get("/student/academic/calendar", response_model=Response)
def get_academic_calendar(type: Optional[str] = None, db: Session = Depends(get_db),
                          uid: int = Depends(require_user_id)):
    q = db.query(AcademicCalendar).filter(AcademicCalendar.is_deleted == 0)
    if type:
        q = q.filter(AcademicCalendar.type == type)
    items = q.order_by(AcademicCalendar.event_time).all()
    return Response(data=[{
        "id": item.id, "title": item.title, "type": item.type,
        "description": item.description,
        "event_time": item.event_time.isoformat() if item.event_time else None,
        "remind_before": item.remind_before, "target_group": item.target_group,
    } for item in items])


# --- 申请进度 ---
# --- 情绪反馈评分 ---
@router.post("/student/psych/feedback", response_model=Response)
def submit_emotion_feedback(req: EmotionFeedbackCreate, db: Session = Depends(get_db),
                             uid: int = Depends(require_permissions("student:psych:list"))):
    from app.services.emotion_service import submit_emotion_feedback as _feedback
    student = db.query(Student).filter(Student.id == req.student_id, Student.is_deleted == 0).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    profile = _feedback(db, req.student_id, req.emotion_score, req.emotion_tag,
                        source="teacher", remark=req.remark)
    return Response(data={
        "emotion_score": profile.emotion_score,
        "risk_level": profile.risk_level,
        "total_interaction_count": profile.total_interaction_count,
    }, message="情绪评分已提交")


@router.post("/student/psych/self-assessment", response_model=Response)
def self_assessment(req: SelfAssessment, db: Session = Depends(get_db),
                     uid: int = Depends(require_user_id)):
    from app.services.emotion_service import submit_emotion_feedback as _feedback
    sid = get_student_id_by_user(uid, db)
    profile = _feedback(db, sid, req.emotion_score, req.emotion_tag,
                        source="self", remark=req.remark)
    return Response(data={
        "emotion_score": profile.emotion_score,
        "risk_level": profile.risk_level,
        "total_interaction_count": profile.total_interaction_count,
    }, message="自评已提交")


@router.post("/student/psych/analyze", response_model=Response)
def analyze_emotion(req: EmotionAnalysisRequest, db: Session = Depends(get_db),
                     uid: int = Depends(require_user_id)):
    from app.services.emotion_service import analyze_emotion_from_text
    if req.student_id and is_employee_or_admin(db, uid):
        sid = req.student_id
    else:
        sid = get_student_id_by_user(uid, db)
    result = analyze_emotion_from_text(db, sid, req.text, source="ai")
    return Response(data=result, message="AI情绪分析完成")


@router.get("/student/psych/history", response_model=Response)
def get_emotion_history(student_id: Optional[int] = None, db: Session = Depends(get_db),
                         uid: int = Depends(require_user_id)):
    from app.services.emotion_service import get_student_emotion_history
    if student_id and is_employee_or_admin(db, uid):
        user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
        if user:
            visible_ids = get_visible_student_ids(db, user)
            if visible_ids is not None and student_id not in visible_ids:
                raise HTTPException(status_code=403, detail="无权查看该学生信息")
        sid = student_id
    elif not is_employee_or_admin(db, uid):
        sid = get_student_id_by_user(uid, db)
    else:
        return Response(data={"emotion_history": []})
    history = get_student_emotion_history(db, sid)
    return Response(data={"emotion_history": history})


@router.get("/student/applications", response_model=Response)
def list_applications(student_id: Optional[int] = None, db: Session = Depends(get_db),
                       uid: int = Depends(require_user_id)):
    if student_id and is_employee_or_admin(db, uid):
        user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
        if user:
            visible_ids = get_visible_student_ids(db, user)
            if visible_ids is not None and student_id not in visible_ids:
                raise HTTPException(status_code=403, detail="无权查看该学生信息")
        sid = student_id
    elif not is_employee_or_admin(db, uid):
        sid = get_student_id_by_user(uid, db)
    else:
        return Response(data=[])
    apps = db.query(ApplicationProgress).filter(
        ApplicationProgress.student_id == sid).order_by(ApplicationProgress.create_time.desc()).all()
    return Response(data=[{
        "id": a.id, "application_type": a.application_type,
        "target_school": a.target_school, "target_major": a.target_major,
        "current_stage": a.current_stage, "stage_progress": a.stage_progress,
        "stages_detail": a.stages_detail, "status": a.status,
        "expected_complete_date": a.expected_complete_date.isoformat() if a.expected_complete_date else None,
        "create_time": a.create_time.isoformat() if a.create_time else None,
    } for a in apps])


# --- 学生 CRUD ---
@router.post("/student/create", response_model=Response)
def create_student(req: StudentCreate, db: Session = Depends(get_db),
                   uid: int = Depends(require_permissions("student:list"))):
    from app.core.security import get_password_hash, create_access_token
    from datetime import datetime

    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    if not user or not is_employee_or_admin(db, uid):
        raise HTTPException(status_code=403, detail="无权创建学生")

    suffix = db.query(SysUser).filter(SysUser.username.like("Stu_%")).count() + 1
    username = f"Stu_{suffix}"
    u = SysUser(
        username=username, real_name=req.real_name,
        password_hash=get_password_hash("123456"),
        user_type="STUDENT", status="正常",
        phone=req.phone, email=req.email or f"{username}@student.com",
    )
    db.add(u)
    db.flush()

    role = db.query(SysRole).filter(SysRole.role_code == "student").first()
    if role:
        db.add(SysUserRole(user_id=u.id, role_id=role.id))

    no = f"S{datetime.now().strftime('%Y%m%d')}{30000 + suffix}"
    try:
        enrollment = datetime.strptime(req.enrollment_date, "%Y-%m-%d").date() if req.enrollment_date else None
    except (ValueError, TypeError):
        enrollment = None

    s = Student(
        student_no=no, real_name=req.real_name,
        gender=req.gender, phone=req.phone, email=req.email,
        education=req.education, target_country=req.target_country,
        project_type=req.project_type, enrollment_date=enrollment,
        class_teacher_id=req.class_teacher_id or (uid if user.user_type == "EMPLOYEE" and user.employee_role == "staff" else None),
        status=req.status,
        user_id=u.id,
    )
    db.add(s)
    db.commit()
    return Response(data={"id": s.id, "student_no": no, "username": username}, message="创建成功")


@router.put("/student/{student_id}", response_model=Response)
def update_student(student_id: int, req: StudentUpdate, db: Session = Depends(get_db),
                   uid: int = Depends(require_permissions("student:list"))):
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    if not user or not is_employee_or_admin(db, uid):
        raise HTTPException(status_code=403, detail="无权操作")
    s = db.query(Student).filter(Student.id == student_id, Student.is_deleted == 0).first()
    if not s:
        raise HTTPException(status_code=404, detail="学生不存在")
    if not can_view_all_students(user):
        visible_ids = get_visible_student_ids(db, user)
        if visible_ids is not None and student_id not in visible_ids:
            raise HTTPException(status_code=403, detail="无权修改该学生")

    update_data = req.model_dump(exclude_unset=True)
    from datetime import datetime
    if "enrollment_date" in update_data and update_data["enrollment_date"]:
        try:
            update_data["enrollment_date"] = datetime.strptime(update_data["enrollment_date"], "%Y-%m-%d").date()
        except (ValueError, TypeError):
            del update_data["enrollment_date"]
    for k, v in update_data.items():
        setattr(s, k, v)
    db.commit()
    return Response(message="更新成功")


@router.delete("/student/{student_id}", response_model=Response)
def delete_student(student_id: int, db: Session = Depends(get_db),
                   uid: int = Depends(require_permissions("student:list"))):
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    if not user or not is_employee_or_admin(db, uid):
        raise HTTPException(status_code=403, detail="无权操作")
    s = db.query(Student).filter(Student.id == student_id, Student.is_deleted == 0).first()
    if not s:
        raise HTTPException(status_code=404, detail="学生不存在")
    if not can_view_all_students(user):
        raise HTTPException(status_code=403, detail="无权删除该学生")

    s.is_deleted = 1
    if s.user_id:
        u = db.query(SysUser).filter(SysUser.id == s.user_id).first()
        if u:
            u.is_deleted = 1
    db.commit()
    return Response(message="删除成功")
