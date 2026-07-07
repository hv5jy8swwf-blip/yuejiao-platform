from sqlalchemy import Column, BigInteger, String, DateTime, Text, Date, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class ReportRecord(Base):
    __tablename__ = "report_record"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    report_type = Column(String(50), nullable=False, comment="报告类型")
    report_name = Column(String(200), nullable=False, comment="报告名称")
    report_date = Column(Date, nullable=False, comment="报告日期")
    time_range = Column(String(50), comment="时间范围")
    report_data = Column(JSON, comment="报告数据")
    ai_insight = Column(Text, comment="AI洞察")
    recommendations = Column(Text, comment="建议")
    file_url = Column(String(500), comment="导出文件URL")
    create_by = Column(BigInteger, comment="创建人")
    create_time = Column(DateTime, server_default=func.now())
