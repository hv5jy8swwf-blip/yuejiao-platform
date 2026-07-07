from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from app.db.base import get_db
from app.core.security import require_user_id, get_password_hash
from app.core.permissions import require_permissions
from app.models.sys_user import SysUser
from app.models.sys_role import SysRole, SysUserRole, SysRoleMenu
from app.models.sys_menu import SysMenu
from app.models.sys_dept import SysDept
from app.models.sys_oper_log import SysOperLog
from app.schemas.system import UserCreate, UserUpdate, RoleCreate, MenuCreate, MenuUpdate, DeptCreate
from app.schemas.common import Response

router = APIRouter(prefix="/system", tags=["系统管理"])


def build_menu_tree(menus: List[SysMenu], parent_id: int = 0) -> List[dict]:
    tree = []
    for m in menus:
        if m.parent_id == parent_id:
            children = build_menu_tree(menus, m.id)
            node = {
                "id": m.id, "menu_name": m.menu_name, "path": m.path,
                "component": m.component, "perms": m.perms, "icon": m.icon,
                "sort": m.sort, "parent_id": m.parent_id, "menu_type": m.menu_type,
                "visible": m.visible, "children": children if children else None,
            }
            tree.append(node)
    return sorted(tree, key=lambda x: x["sort"])


# --- 用户管理 ---
@router.get("/users", response_model=Response)
def list_users(page: int = 1, page_size: int = 20, keyword: Optional[str] = None,
               user_type: Optional[str] = None, status: Optional[str] = None,
               dept_id: Optional[int] = None, db: Session = Depends(get_db),
               uid: int = Depends(require_permissions("system:user:list"))):
    q = db.query(SysUser).filter(SysUser.is_deleted == 0)
    if keyword:
        q = q.filter((SysUser.username.like(f"%{keyword}%")) | (SysUser.real_name.like(f"%{keyword}%")) | (SysUser.phone.like(f"%{keyword}%")))
    if user_type:
        q = q.filter(SysUser.user_type == user_type)
    if status:
        q = q.filter(SysUser.status == status)
    if dept_id:
        q = q.filter(SysUser.dept_id == dept_id)

    total = q.count()
    users = q.order_by(SysUser.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    result = []
    for u in users:
        role_ids = [ur.role_id for ur in db.query(SysUserRole).filter(SysUserRole.user_id == u.id).all()]
        roles = [r.role_name for r in db.query(SysRole).filter(SysRole.id.in_(role_ids)).all()]
        dept_name = None
        if u.dept_id:
            dept = db.query(SysDept).filter(SysDept.id == u.dept_id).first()
            dept_name = dept.dept_name if dept else None
        result.append({
            "id": u.id, "username": u.username, "real_name": u.real_name,
            "user_type": u.user_type, "employee_role": u.employee_role,
            "dept_id": u.dept_id, "dept_name": dept_name,
            "email": u.email, "phone": u.phone, "status": u.status,
            "roles": roles, "create_time": u.create_time.isoformat() if u.create_time else None,
        })

    return Response(data={"total": total, "page": page, "page_size": page_size, "list": result})


@router.get("/users/{user_id}", response_model=Response)
def get_user(user_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:user:list"))):
    u = db.query(SysUser).filter(SysUser.id == user_id, SysUser.is_deleted == 0).first()
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")
    role_ids = [ur.role_id for ur in db.query(SysUserRole).filter(SysUserRole.user_id == u.id).all()]
    return Response(data={"id": u.id, "username": u.username, "real_name": u.real_name,
                          "user_type": u.user_type, "email": u.email, "phone": u.phone,
                          "dept_id": u.dept_id, "status": u.status, "role_ids": role_ids})


@router.post("/users", response_model=Response)
def create_user(req: UserCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:user:list"))):
    if db.query(SysUser).filter(SysUser.username == req.username).first():
        raise HTTPException(status_code=409, detail="用户名已存在")
    user = SysUser(username=req.username, password_hash=get_password_hash(req.password),
                   real_name=req.real_name, user_type=req.user_type, employee_role=req.employee_role,
                   dept_id=req.dept_id, email=req.email, phone=req.phone, status="正常", create_by=uid)
    db.add(user)
    db.flush()
    if req.role_ids:
        for rid in req.role_ids:
            db.add(SysUserRole(user_id=user.id, role_id=rid))
    db.commit()
    return Response(data={"id": user.id}, message="创建成功")


@router.put("/users/{user_id}", response_model=Response)
def update_user(user_id: int, req: UserUpdate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:user:list"))):
    user = db.query(SysUser).filter(SysUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    for k, v in req.model_dump(exclude_none=True).items():
        if k == "role_ids":
            db.query(SysUserRole).filter(SysUserRole.user_id == user_id).delete()
            for rid in v:
                db.add(SysUserRole(user_id=user_id, role_id=rid))
        else:
            setattr(user, k, v)
    user.update_by = uid
    db.commit()
    return Response(message="更新成功")


@router.delete("/users/{user_id}", response_model=Response)
def delete_user(user_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:user:list"))):
    user = db.query(SysUser).filter(SysUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    user.is_deleted = 1
    db.commit()
    return Response(message="删除成功")


# --- 角色管理 ---
@router.get("/roles", response_model=Response)
def list_roles(db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:role:list"))):
    roles = db.query(SysRole).all()
    result = []
    for r in roles:
        menu_ids = [rm.menu_id for rm in db.query(SysRoleMenu).filter(SysRoleMenu.role_id == r.id).all()]
        result.append({"id": r.id, "role_name": r.role_name, "role_code": r.role_code,
                       "description": r.description, "status": r.status, "menu_ids": menu_ids})
    return Response(data=result)


@router.post("/roles", response_model=Response)
def create_role(req: RoleCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:role:list"))):
    role = SysRole(role_name=req.role_name, role_code=req.role_code, description=req.description, status="正常")
    db.add(role)
    db.flush()
    if req.menu_ids:
        for mid in req.menu_ids:
            db.add(SysRoleMenu(role_id=role.id, menu_id=mid))
    db.commit()
    return Response(data={"id": role.id}, message="创建成功")


@router.put("/roles/{role_id}", response_model=Response)
def update_role(role_id: int, req: RoleCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:role:list"))):
    role = db.query(SysRole).filter(SysRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    role.role_name = req.role_name
    role.role_code = req.role_code
    role.description = req.description
    db.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id).delete()
    if req.menu_ids:
        for mid in req.menu_ids:
            db.add(SysRoleMenu(role_id=role_id, menu_id=mid))
    db.commit()
    return Response(message="更新成功")


@router.delete("/roles/{role_id}", response_model=Response)
def delete_role(role_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:role:list"))):
    role = db.query(SysRole).filter(SysRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    ref_count = db.query(SysUserRole).filter(SysUserRole.role_id == role_id).count()
    if ref_count > 0:
        raise HTTPException(status_code=400, detail=f"该角色被 {ref_count} 个用户引用，无法删除")
    db.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id).delete()
    db.query(SysUserRole).filter(SysUserRole.role_id == role_id).delete()
    db.delete(role)
    db.commit()
    return Response(message="删除成功")


# --- 菜单管理 ---
@router.get("/menus/tree", response_model=Response)
def get_menu_tree(db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:menu:list"))):
    menus = db.query(SysMenu).order_by(SysMenu.sort).all()
    return Response(data=build_menu_tree(menus))


@router.get("/menus/current", response_model=Response)
def get_current_menus(db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    user = db.query(SysUser).filter(SysUser.id == uid).first()
    if not user:
        return Response(data=[])

    if user.user_type == "ADMIN" or user.employee_role == "admin":
        menus = db.query(SysMenu).order_by(SysMenu.sort).all()
    else:
        role_ids = [ur.role_id for ur in db.query(SysUserRole).filter(SysUserRole.user_id == uid).all()]
        menu_ids = [rm.menu_id for rm in db.query(SysRoleMenu).filter(SysRoleMenu.role_id.in_(role_ids)).all()]
        menus = db.query(SysMenu).filter(SysMenu.id.in_(menu_ids), SysMenu.visible == 1).order_by(SysMenu.sort).all()

    return Response(data=build_menu_tree(menus))


@router.post("/menus", response_model=Response)
def create_menu(req: MenuCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:menu:list"))):
    menu = SysMenu(**req.model_dump())
    db.add(menu)
    db.commit()
    return Response(data={"id": menu.id}, message="创建成功")


@router.put("/menus/{menu_id}", response_model=Response)
def update_menu(menu_id: int, req: MenuUpdate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:menu:list"))):
    menu = db.query(SysMenu).filter(SysMenu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="菜单不存在")
    for k, v in req.model_dump(exclude_none=True).items():
        setattr(menu, k, v)
    db.commit()
    return Response(message="更新成功")


@router.delete("/menus/{menu_id}", response_model=Response)
def delete_menu(menu_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:menu:list"))):
    menu = db.query(SysMenu).filter(SysMenu.id == menu_id).first()
    if not menu:
        raise HTTPException(status_code=404, detail="菜单不存在")
    child_count = db.query(SysMenu).filter(SysMenu.parent_id == menu_id).count()
    if child_count > 0:
        raise HTTPException(status_code=400, detail="该菜单存在子菜单，请先删除子菜单")
    db.query(SysRoleMenu).filter(SysRoleMenu.menu_id == menu_id).delete()
    db.delete(menu)
    db.commit()
    return Response(message="删除成功")


# --- 部门管理 ---
@router.get("/depts/tree", response_model=Response)
def get_dept_tree(db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:dept:list"))):
    depts = db.query(SysDept).order_by(SysDept.sort).all()

    def build_tree(parent_id=0):
        tree = []
        for d in depts:
            if d.parent_id == parent_id:
                children = build_tree(d.id)
                node = {"id": d.id, "dept_name": d.dept_name, "dept_code": d.dept_code,
                        "parent_id": d.parent_id, "sort": d.sort, "leader": d.leader,
                        "phone": d.phone, "email": d.email, "status": d.status,
                        "children": children if children else None}
                tree.append(node)
        return sorted(tree, key=lambda x: x["sort"])

    return Response(data=build_tree())


@router.get("/depts", response_model=Response)
def list_depts(db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:dept:list"))):
    depts = db.query(SysDept).all()
    return Response(data=[{"id": d.id, "dept_name": d.dept_name, "dept_code": d.dept_code,
                           "parent_id": d.parent_id, "sort": d.sort, "leader": d.leader,
                           "phone": d.phone, "email": d.email, "status": d.status} for d in depts])


@router.post("/depts", response_model=Response)
def create_dept(req: DeptCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:dept:list"))):
    dept = SysDept(**req.model_dump())
    db.add(dept)
    db.commit()
    return Response(data={"id": dept.id}, message="创建成功")


@router.put("/depts/{dept_id}", response_model=Response)
def update_dept(dept_id: int, req: DeptCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:dept:list"))):
    dept = db.query(SysDept).filter(SysDept.id == dept_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="部门不存在")
    for k, v in req.model_dump(exclude_none=True).items():
        setattr(dept, k, v)
    db.commit()
    return Response(message="更新成功")


@router.delete("/depts/{dept_id}", response_model=Response)
def delete_dept(dept_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:dept:list"))):
    dept = db.query(SysDept).filter(SysDept.id == dept_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="部门不存在")
    child_count = db.query(SysDept).filter(SysDept.parent_id == dept_id).count()
    if child_count > 0:
        raise HTTPException(status_code=400, detail="该部门存在子部门，请先删除子部门")
    user_count = db.query(SysUser).filter(SysUser.dept_id == dept_id).count()
    if user_count > 0:
        raise HTTPException(status_code=400, detail=f"该部门下有 {user_count} 个用户，无法删除")
    db.delete(dept)
    db.commit()
    return Response(message="删除成功")


# --- 操作日志 ---
@router.get("/oper-logs", response_model=Response)
def list_oper_logs(page: int = 1, page_size: int = 20, module: Optional[str] = None,
                   oper_user: Optional[str] = None, status: Optional[int] = None,
                   start_time: Optional[str] = None, end_time: Optional[str] = None,
                   db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:dept:list"))):
    q = db.query(SysOperLog)
    if module:
        q = q.filter(SysOperLog.module == module)
    if oper_user:
        q = q.filter(SysOperLog.oper_user.like(f"%{oper_user}%"))
    if status is not None:
        q = q.filter(SysOperLog.status == status)
    total = q.count()
    logs = q.order_by(SysOperLog.oper_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": l.id, "module": l.module, "operation": l.operation, "method": l.method,
        "oper_user": l.oper_user, "oper_ip": l.oper_ip, "status": l.status,
        "cost_time": l.cost_time, "oper_time": l.oper_time.isoformat() if l.oper_time else None,
    } for l in logs]})


# --- 管理后台首页统计 ---
@router.get("/dashboard-stats", response_model=Response)
def dashboard_stats(db: Session = Depends(get_db), uid: int = Depends(require_permissions("system:user:list"))):
    from app.models.sys_agent import SysAgent

    total_users = db.query(SysUser).filter(SysUser.is_deleted == 0).count()
    stu_count = db.query(SysUser).filter(SysUser.is_deleted == 0, SysUser.user_type == "STUDENT").count()
    emp_count = db.query(SysUser).filter(SysUser.is_deleted == 0, SysUser.user_type == "EMPLOYEE").count()
    admin_count = db.query(SysUser).filter(SysUser.is_deleted == 0, SysUser.user_type == "ADMIN").count()
    agent_count = db.query(SysAgent).filter(SysAgent.is_deleted == 0).count() if hasattr(SysAgent, 'is_deleted') else db.query(SysAgent).count()

    return Response(data={
        "total_users": total_users,
        "total_students": stu_count,
        "total_employees": emp_count,
        "total_admins": admin_count,
        "agent_count": agent_count,
    })
