from sqlalchemy import Column, BigInteger, String, DateTime, Text, Integer, SmallInteger, DECIMAL, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class EventLecture(Base):
    __tablename__ = "event_lecture"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    event_name = Column(String(200), nullable=False, comment="活动名称")
    event_type = Column(String(20), nullable=False, comment="类型")
    category = Column(String(50), comment="分类")
    start_time = Column(DateTime, nullable=False, comment="开始时间")
    end_time = Column(DateTime, nullable=False, comment="结束时间")
    location = Column(String(500), comment="地点")
    description = Column(Text, comment="详情")
    cover_image = Column(String(500), comment="封面图")
    speaker = Column(String(100), comment="主讲人")
    max_participants = Column(Integer, comment="最大人数")
    current_participants = Column(Integer, default=0, comment="当前报名")
    status = Column(String(20), nullable=False, default="未开始", comment="状态")
    create_by = Column(BigInteger, comment="创建人")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(SmallInteger, default=0)


class EventRegistration(Base):
    __tablename__ = "event_registration"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    event_id = Column(BigInteger, nullable=False, comment="活动ID")
    customer_name = Column(String(50), nullable=False, comment="姓名")
    phone = Column(String(20), nullable=False, comment="手机号")
    email = Column(String(100), comment="邮箱")
    wechat = Column(String(50), comment="微信号")
    remark = Column(String(500), comment="备注")
    status = Column(String(20), nullable=False, default="已报名", comment="状态")
    user_id = Column(BigInteger, comment="关联用户ID")
    create_time = Column(DateTime, server_default=func.now())


class CourseProject(Base):
    __tablename__ = "course_project"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_name = Column(String(200), nullable=False, comment="项目名称")
    project_code = Column(String(50), unique=True, nullable=False, comment="项目编码")
    category = Column(String(50), comment="类别")
    country = Column(String(50), comment="国家")
    duration = Column(String(100), comment="学制")
    price = Column(DECIMAL(12, 2), comment="价格")
    target_audience = Column(Text, comment="适合人群")
    description = Column(Text, comment="介绍")
    features = Column(JSON, comment="特色")
    cover_image = Column(String(500), comment="封面")
    sort = Column(Integer, default=0, comment="排序")
    status = Column(String(10), nullable=False, default="正常", comment="状态")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(SmallInteger, default=0)
