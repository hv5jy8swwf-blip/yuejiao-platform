from sqlalchemy import Column, BigInteger, String, DateTime, Text, Date, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class EmployeeDailyReport(Base):
    __tablename__ = "employee_daily_report"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    employee_id = Column(BigInteger, nullable=False, comment="员工ID")
    report_date = Column(Date, nullable=False, comment="日报日期")
    content = Column(Text, nullable=False, comment="日报内容")
    ai_summary = Column(Text, comment="AI摘要")
    work_categories = Column(JSON, comment="工作分类")
    status = Column(String(20), nullable=False, default="已提交", comment="状态")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
