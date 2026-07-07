from sqlalchemy import Column, BigInteger, String, DateTime, Text, Integer, SmallInteger
from sqlalchemy.sql import func
from app.db.base import Base


class CrmLead(Base):
    __tablename__ = "crm_lead"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_name = Column(String(50), nullable=False, comment="客户姓名")
    phone = Column(String(20), nullable=False, comment="手机号")
    email = Column(String(100), comment="邮箱")
    wechat = Column(String(50), comment="微信号")
    gender = Column(String(10), comment="性别")
    age = Column(Integer, comment="年龄")
    education = Column(String(50), comment="学历")
    target_country = Column(String(50), comment="意向国家")
    target_project = Column(String(100), comment="意向项目")
    budget_range = Column(String(50), comment="预算范围")
    background_info = Column(Text, comment="背景信息")
    source = Column(String(50), comment="客户来源")
    status = Column(String(20), nullable=False, default="新增意向", comment="状态")
    lead_score = Column(Integer, comment="客户评分")
    owner_employee_id = Column(BigInteger, nullable=False, comment="负责员工ID")
    next_follow_time = Column(DateTime, comment="下次跟进时间")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(SmallInteger, default=0, comment="软删除")


class CrmFollowRecord(Base):
    __tablename__ = "crm_follow_record"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    lead_id = Column(BigInteger, nullable=False, comment="客户ID")
    follow_type = Column(String(20), nullable=False, comment="跟进方式")
    content = Column(Text, nullable=False, comment="跟进内容")
    next_follow_time = Column(DateTime, comment="下次跟进时间")
    next_follow_content = Column(String(500), comment="下次跟进计划")
    create_by = Column(BigInteger, nullable=False, comment="跟进人")
    create_time = Column(DateTime, server_default=func.now())


class CrmLeadTag(Base):
    __tablename__ = "crm_lead_tag"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    lead_id = Column(BigInteger, nullable=False, comment="客户ID")
    tag_name = Column(String(50), nullable=False, comment="标签")
    create_time = Column(DateTime, server_default=func.now())
