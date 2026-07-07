from functools import wraps
from typing import List
from fastapi import HTTPException, status
from app.core.security import require_user_id
from app.db.base import get_db
from app.models.sys_user import SysUser
from app.models.sys_role import SysUserRole, SysRole, SysRoleMenu
from app.models.sys_menu import SysMenu


def require_permissions(permissions: List[str]):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            token = kwargs.get("token")
            if not token:
                user_id = kwargs.get("current_user_id")
                if not user_id:
                    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未认证")
            else:
                user_id = require_user_id(token)

            db = next(get_db())
            user = db.query(SysUser).filter(SysUser.id == user_id, SysUser.is_deleted == 0).first()
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")

            if user.user_type == "ADMIN" or user.employee_role == "admin":
                return await func(*args, **kwargs)

            role_ids = [ur.role_id for ur in db.query(SysUserRole).filter(SysUserRole.user_id == user_id).all()]
            menu_perms = (
                db.query(SysMenu.perms)
                .join(SysRoleMenu, SysRoleMenu.menu_id == SysMenu.id)
                .filter(SysRoleMenu.role_id.in_(role_ids), SysMenu.perms.isnot(None), SysMenu.perms != "")
                .all()
            )
            user_perms = {mp[0] for mp in menu_perms if mp[0]}

            for perm in permissions:
                if perm in user_perms:
                    return await func(*args, **kwargs)

            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权限访问")

        return wrapper
    return decorator
