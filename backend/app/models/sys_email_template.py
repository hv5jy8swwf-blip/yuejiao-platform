from sqlalchemy import Column, BigInteger, String, DateTime, Text
from sqlalchemy.sql import func
from app.db.base import Base


class SysEmailTemplate(Base):
    __tablename__ = "sys_email_template"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    template_code = Column(String(50), unique=True, nullable=False, comment="模板编码")
    template_name = Column(String(100), nullable=False, comment="模板名称")
    subject = Column(String(200), nullable=False, comment="邮件主题")
    content = Column(Text, nullable=False, comment="邮件内容")
    status = Column(String(10), nullable=False, default="正常", comment="状态")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
