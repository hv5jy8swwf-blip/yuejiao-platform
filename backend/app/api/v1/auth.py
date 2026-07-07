import random
import threading
import time
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta, datetime, timezone

from app.db.base import get_db
from app.core.security import (
    verify_password, get_password_hash, create_access_token, create_refresh_token,
    decode_token, require_user_id, get_current_user_id
)
from app.core.config import settings
from app.models.sys_user import SysUser
from app.models.sys_role import SysRole, SysUserRole
from app.models.sys_menu import SysMenu
from app.models.sys_role import SysRoleMenu
from app.models.student_models import Student
from app.schemas.auth import (
    LoginRequest, RefreshTokenRequest, RegisterRequest, SendCodeRequest,
    ResetPasswordRequest, ChangePasswordRequest, LoginResponse, UserInfo
)
from app.schemas.common import Response

router = APIRouter(prefix="/auth", tags=["用户认证"])

# ── Verification code store (in-memory, TTL 10min) ──
_verify_codes: dict[str, dict] = {}
_verify_lock = threading.Lock()
CODE_TTL = 600  # 10 minutes


def _purge_expired_codes():
    now = time.time()
    with _verify_lock:
        expired = [k for k, v in _verify_codes.items() if v["expires"] < now]
        for k in expired:
            del _verify_codes[k]


def _generate_code(target: str) -> str:
    _purge_expired_codes()
    code = str(random.randint(100000, 999999))
    with _verify_lock:
        _verify_codes[target] = {"code": code, "expires": time.time() + CODE_TTL}
    return code


def _verify_code(target: str, code: str) -> bool:
    _purge_expired_codes()
    with _verify_lock:
        entry = _verify_codes.get(target)
        if not entry:
            return False
        if entry["code"] != code:
            return False
        del _verify_codes[target]
        return True


@router.post("/login", response_model=Response)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(
        SysUser.username == req.username,
        SysUser.is_deleted == 0
    ).first()

    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名或密码错误")

    if user.status != "正常":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="账号已被禁用")

    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})

    role_ids = [ur.role_id for ur in db.query(SysUserRole).filter(SysUserRole.user_id == user.id).all()]
    roles = [r.role_code for r in db.query(SysRole).filter(SysRole.id.in_(role_ids)).all()]

    perms = []
    if roles and "admin" in roles:
        perms = ["*"]
    else:
        menu_perms = (
            db.query(SysMenu.perms)
            .join(SysRoleMenu, SysRoleMenu.menu_id == SysMenu.id)
            .filter(SysRoleMenu.role_id.in_(role_ids), SysMenu.perms.isnot(None))
            .all()
        )
        perms = list(set(mp[0] for mp in menu_perms if mp[0]))

    dept_name = None
    if user.dept_id:
        from app.models.sys_dept import SysDept
        dept = db.query(SysDept).filter(SysDept.id == user.dept_id).first()
        dept_name = dept.dept_name if dept else None

    return Response(data=LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user_info=UserInfo(
            id=user.id, username=user.username, real_name=user.real_name,
            user_type=user.user_type, employee_role=user.employee_role,
            dept_id=user.dept_id, dept_name=dept_name,
            email=user.email, phone=user.phone, avatar=user.avatar,
            status=user.status, roles=roles, permissions=perms,
            create_time=user.create_time,
        ),
    ).model_dump())


@router.post("/refresh", response_model=Response)
def refresh_token(req: RefreshTokenRequest, db: Session = Depends(get_db)):
    payload = decode_token(req.refresh_token)
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的刷新令牌")

    user_id = int(payload["sub"])
    user = db.query(SysUser).filter(SysUser.id == user_id, SysUser.is_deleted == 0).first()
    if not user or user.status != "正常":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户不存在或已禁用")

    new_access = create_access_token(data={"sub": str(user.id)})
    new_refresh = create_refresh_token(data={"sub": str(user.id)})
    return Response(data={"access_token": new_access, "refresh_token": new_refresh, "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60})


@router.post("/register", response_model=Response)
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if not _verify_code(req.phone, req.code) and not (req.email and _verify_code(req.email, req.code)):
        raise HTTPException(status_code=400, detail="验证码错误或已过期")
    existing = db.query(SysUser).filter(SysUser.username == req.username).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="用户名已存在")

    if req.user_type not in ("STUDENT", "VISITOR"):
        raise HTTPException(status_code=400, detail="不允许注册该用户类型")

    user = SysUser(
        username=req.username,
        password_hash=get_password_hash(req.password),
        real_name=req.real_name,
        user_type=req.user_type,
        phone=req.phone,
        email=req.email,
        status="正常",
    )
    db.add(user)
    db.flush()

    if req.user_type == "STUDENT":
        role_code = "student"
        from datetime import datetime, timezone
        import random
        student_no = f"S{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}{random.randint(100,999)}"
        student = Student(
            student_no=student_no, real_name=req.real_name,
            phone=req.phone, email=req.email,
            user_id=user.id, status="在读",
        )
        db.add(student)
    else:
        role_code = "visitor"

    role = db.query(SysRole).filter(SysRole.role_code == role_code).first()
    if role:
        db.add(SysUserRole(user_id=user.id, role_id=role.id))

    db.commit()
    return Response(data={"user_id": user.id}, message="注册成功")


@router.get("/me", response_model=Response)
def get_me(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.id == user_id, SysUser.is_deleted == 0).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    role_ids = [ur.role_id for ur in db.query(SysUserRole).filter(SysUserRole.user_id == user_id).all()]
    roles = [r.role_code for r in db.query(SysRole).filter(SysRole.id.in_(role_ids)).all()]
    dept_name = None
    if user.dept_id:
        from app.models.sys_dept import SysDept
        dept = db.query(SysDept).filter(SysDept.id == user.dept_id).first()
        dept_name = dept.dept_name if dept else None

    return Response(data=UserInfo(
        id=user.id, username=user.username, real_name=user.real_name,
        user_type=user.user_type, employee_role=user.employee_role,
        dept_id=user.dept_id, dept_name=dept_name,
        email=user.email, phone=user.phone, avatar=user.avatar,
        status=user.status, roles=roles, permissions=[],
        create_time=user.create_time,
    ).model_dump())


@router.put("/password", response_model=Response)
def change_password(req: ChangePasswordRequest, user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.id == user_id).first()
    if not verify_password(req.old_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误")

    user.password_hash = get_password_hash(req.new_password)
    db.commit()
    return Response(message="密码修改成功")


@router.post("/send-code", response_model=Response)
def send_code(req: SendCodeRequest):
    target = req.target
    code = _generate_code(target)
    is_email = "@" in target
    if is_email:
        from app.utils.email import EmailService
        ok = EmailService.send_verification_code(target, code)
        if not ok:
            return Response(message="邮件发送失败，请检查邮箱地址或联系管理员", code=500)
    else:
        print(f"[SMS Mock] To: {target}, Code: {code}")
    return Response(data={"expires_in": CODE_TTL}, message="验证码发送成功")


@router.post("/reset-password", response_model=Response)
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    if not _verify_code(req.target, req.code):
        raise HTTPException(status_code=400, detail="验证码错误或已过期")
    user = db.query(SysUser).filter(
        (SysUser.username == req.target) | (SysUser.phone == req.target) | (SysUser.email == req.target),
        SysUser.is_deleted == 0
    ).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

    user.password_hash = get_password_hash(req.new_password)
    db.commit()
    return Response(message="密码重置成功")
