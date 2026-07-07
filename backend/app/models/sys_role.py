from sqlalchemy import Column, BigInteger, String, DateTime
from sqlalchemy.sql import func
from app.db.base import Base


class SysRole(Base):
    __tablename__ = "sys_role"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    role_name = Column(String(50), nullable=False, comment="角色名称")
    role_code = Column(String(50), unique=True, nullable=False, comment="角色编码")
    description = Column(String(255), comment="描述")
    status = Column(String(10), nullable=False, default="正常", comment="状态")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class SysUserRole(Base):
    __tablename__ = "sys_user_role"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, comment="用户ID")
    role_id = Column(BigInteger, nullable=False, comment="角色ID")
    create_time = Column(DateTime, server_default=func.now())


class SysRoleMenu(Base):
    __tablename__ = "sys_role_menu"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    role_id = Column(BigInteger, nullable=False, comment="角色ID")
    menu_id = Column(BigInteger, nullable=False, comment="菜单ID")
    create_time = Column(DateTime, server_default=func.now())
