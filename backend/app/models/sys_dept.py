from sqlalchemy import Column, BigInteger, String, DateTime, Integer
from sqlalchemy.sql import func
from app.db.base import Base


class SysDept(Base):
    __tablename__ = "sys_dept"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    dept_name = Column(String(50), nullable=False, comment="部门名称")
    dept_code = Column(String(50), unique=True, nullable=False, comment="部门编码")
    parent_id = Column(BigInteger, nullable=False, default=0, comment="父部门ID")
    sort = Column(Integer, nullable=False, default=0, comment="排序")
    leader = Column(String(50), comment="负责人")
    phone = Column(String(20), comment="电话")
    email = Column(String(100), comment="邮箱")
    status = Column(String(10), nullable=False, default="正常", comment="状态")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
