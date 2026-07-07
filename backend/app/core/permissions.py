from typing import List
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.core.security import require_user_id
from app.models.sys_user import SysUser
from app.models.sys_role import SysUserRole, SysRoleMenu
from app.models.sys_menu import SysMenu


def require_current_user(uid: int = Depends(require_user_id), db: Session = Depends(get_db)) -> SysUser:
    user = db.query(SysUser).filter(
        SysUser.id == uid, SysUser.is_deleted == 0
    ).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在"
        )
    if user.status != "正常":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="账号已被禁用"
        )
    return user


class PermissionChecker:
    def __init__(self, required_permissions: List[str]):
        self.required_permissions = required_permissions

    def __call__(self, user: SysUser = Depends(require_current_user)):
        uid = user.id
        user_type = user.user_type
        employee_role = user.employee_role

        if user_type == "ADMIN" or employee_role == "admin":
            return uid

        db = next(get_db())
        try:
            role_ids = [
                r.role_id
                for r in db.query(SysUserRole).filter(SysUserRole.user_id == uid).all()
            ]
            if not role_ids:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, detail="无权限访问"
                )

            menu_perms = (
                db.query(SysMenu.perms)
                .join(SysRoleMenu, SysRoleMenu.menu_id == SysMenu.id)
                .filter(
                    SysRoleMenu.role_id.in_(role_ids),
                    SysMenu.perms.isnot(None),
                    SysMenu.perms != "",
                )
                .all()
            )
            user_perms = {mp[0] for mp in menu_perms if mp[0]}

            for perm in self.required_permissions:
                if perm in user_perms:
                    return uid

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"无权限访问，需要权限: {', '.join(self.required_permissions)}",
            )
        finally:
            db.close()


def require_permissions(*permissions: str):
    return PermissionChecker(list(permissions))
