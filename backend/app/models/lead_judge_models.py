from sqlalchemy import Column, BigInteger, String, DateTime, Text, Integer, SmallInteger, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class LeadJudgeTask(Base):
    __tablename__ = "lead_judge_task"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_name = Column(String(200), nullable=False, comment="任务名称")
    source_type = Column(String(30), nullable=False, comment="来源类型")
    file_url = Column(String(500), comment="文件URL")
    total_count = Column(Integer, default=0, comment="总数")
    success_count = Column(Integer, default=0, comment="成功数")
    fail_count = Column(Integer, default=0, comment="失败数")
    status = Column(String(20), nullable=False, default="处理中", comment="状态")
    error_msg = Column(String(500), comment="错误信息")
    create_by = Column(BigInteger, comment="创建人")
    create_time = Column(DateTime, server_default=func.now())
    complete_time = Column(DateTime, comment="完成时间")


class LeadJudgeResult(Base):
    __tablename__ = "lead_judge_result"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_id = Column(BigInteger, nullable=True, comment="任务ID")
    customer_name = Column(String(50), comment="客户姓名")
    raw_data = Column(JSON, comment="原始数据")
    extracted_info = Column(JSON, comment="提取信息")
    match_score = Column(Integer, comment="匹配分")
    match_result = Column(String(20), comment="匹配结果")
    judge_reason = Column(Text, comment="研判说明")
    recommended_projects = Column(JSON, comment="推荐项目")
    is_converted = Column(SmallInteger, default=0, comment="已转化")
    converted_lead_id = Column(BigInteger, comment="转化客户ID")
    create_time = Column(DateTime, server_default=func.now())
