from sqlalchemy import Column, BigInteger, String, DateTime, ForeignKey, Text, Integer, Date, JSON, DECIMAL, SmallInteger
from sqlalchemy.sql import func
from app.db.base import Base


class SysUser(Base):
    __tablename__ = "sys_user"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, comment="用户名")
    password_hash = Column(String(255), nullable=False, comment="加密密码")
    real_name = Column(String(50), nullable=False, comment="真实姓名")
    user_type = Column(String(20), nullable=False, comment="用户类型：ADMIN/EMPLOYEE/STUDENT/VISITOR/GUEST")
    employee_role = Column(String(50), comment="员工角色：admin/manager/staff")
    dept_id = Column(BigInteger, comment="部门ID")
    email = Column(String(100), comment="邮箱")
    phone = Column(String(20), comment="手机号")
    avatar = Column(String(255), comment="头像URL")
    gender = Column(String(10), comment="性别")
    bio = Column(String(500), comment="个人简介")
    status = Column(String(10), nullable=False, default="正常", comment="状态：正常/禁用")
    create_time = Column(DateTime, server_default=func.now(), comment="创建时间")
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    create_by = Column(BigInteger, comment="创建人")
    update_by = Column(BigInteger, comment="更新人")
    is_deleted = Column(SmallInteger, default=0, comment="软删除标记")
