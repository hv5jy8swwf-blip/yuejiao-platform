from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.core.security import require_user_id
from app.models.sys_user import SysUser
from app.models.student_models import Student
from app.models.social_models import UserFollow, ForumPost, PrivateMessage
from app.models.employee_models import EmployeeDailyReport
from app.schemas.social import ProfileUpdate, FriendRequest
from app.schemas.common import Response

router = APIRouter(tags=["个人中心"])


@router.get("/profile", response_model=Response)
def get_profile(db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    post_count = db.query(ForumPost).filter(ForumPost.user_id == uid, ForumPost.is_deleted == 0).count()
    friend_count = db.query(UserFollow).filter(
        ((UserFollow.user_id == uid) | (UserFollow.friend_id == uid)),
        UserFollow.status == "accepted",
    ).count()
    unread_count = db.query(PrivateMessage).filter(
        PrivateMessage.receiver_id == uid, PrivateMessage.is_read == False,
    ).count()
    daily_report_count = db.query(EmployeeDailyReport).filter(
        EmployeeDailyReport.employee_id == uid,
    ).count()

    data = {
        "id": user.id, "username": user.username, "user_type": user.user_type,
        "real_name": user.real_name, "phone": user.phone, "email": user.email,
        "avatar": user.avatar, "gender": user.gender, "bio": user.bio,
        "status": user.status, "create_time": user.create_time.isoformat() if user.create_time else None,
        "stats": {
            "post_count": post_count, "friend_count": friend_count,
            "unread_count": unread_count, "daily_report_count": daily_report_count,
        },
    }
    if user.user_type == "STUDENT":
        student = db.query(Student).filter(Student.user_id == uid, Student.is_deleted == 0).first()
        if student:
            data.update({
                "student_no": student.student_no, "gender": student.gender,
                "education": student.education, "target_country": student.target_country,
                "project_type": student.project_type, "status": student.status,
                "enrollment_date": student.enrollment_date.isoformat() if student.enrollment_date else None,
            })
    return Response(data=data)


@router.put("/profile", response_model=Response)
def update_profile(req: ProfileUpdate, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    user = db.query(SysUser).filter(SysUser.id == uid, SysUser.is_deleted == 0).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if req.real_name is not None:
        user.real_name = req.real_name
    if req.phone is not None:
        user.phone = req.phone
    if req.email is not None:
        user.email = req.email
    if req.gender is not None:
        user.gender = req.gender
    if req.bio is not None:
        user.bio = req.bio
    db.commit()
    return Response(message="更新成功")


@router.get("/profile/friends", response_model=Response)
def list_friends(status: str = "accepted", db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    q = db.query(UserFollow).filter(
        (UserFollow.user_id == uid) | (UserFollow.friend_id == uid),
        UserFollow.status == status,
    )
    follows = q.order_by(UserFollow.create_time.desc()).all()
    result = []
    for f in follows:
        friend_id = f.friend_id if f.user_id == uid else f.user_id
        friend = db.query(SysUser).filter(SysUser.id == friend_id, SysUser.is_deleted == 0).first()
        if not friend:
            continue
        result.append({
            "id": f.id, "friend_id": friend_id,
            "username": friend.username, "real_name": friend.real_name,
            "avatar": friend.avatar, "status": f.status, "remark": f.remark,
            "create_time": f.create_time.isoformat() if f.create_time else None,
        })
    return Response(data=result)


@router.get("/profile/activity", response_model=Response)
def get_activity(page: int = 1, page_size: int = 10, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    from app.models.social_models import UserFeed
    from app.models.social_models import ForumComment
    from app.models.student_models import StudentFeedbackTicket
    activities = []

    posts = db.query(ForumPost).filter(ForumPost.user_id == uid, ForumPost.is_deleted == 0).order_by(ForumPost.create_time.desc()).limit(5).all()
    for p in posts:
        activities.append({"type": "post", "content": f"发布了帖子「{p.title}」", "time": p.create_time.isoformat() if p.create_time else None})

    feeds = db.query(UserFeed).filter(UserFeed.user_id == uid, UserFeed.is_deleted == 0).order_by(UserFeed.create_time.desc()).limit(5).all()
    for f in feeds:
        activities.append({"type": "feed", "content": f"发布了动态「{f.content[:50]}」", "time": f.create_time.isoformat() if f.create_time else None})

    comments = db.query(ForumComment).filter(ForumComment.user_id == uid, ForumComment.is_deleted == 0).order_by(ForumComment.create_time.desc()).limit(5).all()
    for c in comments:
        activities.append({"type": "comment", "content": f"评论了帖子「{c.content[:50]}」", "time": c.create_time.isoformat() if c.create_time else None})

    from app.models.student_models import Student
    student = db.query(Student).filter(Student.user_id == uid, Student.is_deleted == 0).first()
    if student:
        feedbacks = db.query(StudentFeedbackTicket).filter(StudentFeedbackTicket.student_id == student.id).order_by(StudentFeedbackTicket.create_time.desc()).limit(5).all()
        for f in feedbacks:
            activities.append({"type": "feedback", "content": f"提交了反馈「{f.title}」", "time": f.create_time.isoformat() if f.create_time else None})

    activities.sort(key=lambda x: x["time"] or "", reverse=True)
    activities = activities[:page_size]
    return Response(data=activities)
