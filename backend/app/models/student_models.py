from sqlalchemy import Column, BigInteger, String, DateTime, Text, Date, Integer, SmallInteger, JSON, DECIMAL
from sqlalchemy.sql import func
from app.db.base import Base


class Student(Base):
    __tablename__ = "student"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_no = Column(String(50), unique=True, nullable=False, comment="学号")
    real_name = Column(String(50), nullable=False, comment="姓名")
    gender = Column(String(10), comment="性别")
    birth_date = Column(Date, comment="出生日期")
    phone = Column(String(20), comment="手机号")
    email = Column(String(100), comment="邮箱")
    education = Column(String(50), comment="学历")
    target_country = Column(String(50), comment="目标国家")
    project_type = Column(String(50), comment="项目类型")
    enrollment_date = Column(Date, comment="入学日期")
    expected_graduation_date = Column(Date, comment="预计毕业日期")
    class_teacher_id = Column(BigInteger, comment="班主任ID")
    status = Column(String(20), nullable=False, default="在读", comment="状态")
    address = Column(String(500), comment="地址")
    emergency_contact = Column(String(50), comment="紧急联系人")
    emergency_phone = Column(String(20), comment="紧急电话")
    user_id = Column(BigInteger, comment="关联用户ID")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(SmallInteger, default=0)


class StudentAdminService(Base):
    __tablename__ = "student_admin_service"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(BigInteger, nullable=False, comment="学生ID")
    service_type = Column(String(30), nullable=False, comment="服务类型")
    title = Column(String(200), comment="标题")
    start_time = Column(DateTime, comment="开始时间")
    end_time = Column(DateTime, comment="结束时间")
    reason = Column(Text, comment="事由")
    annex = Column(String(500), comment="附件")
    status = Column(String(20), nullable=False, default="待审批", comment="状态")
    approver_id = Column(BigInteger, comment="审批人")
    approve_comment = Column(Text, comment="审批意见")
    approve_time = Column(DateTime, comment="审批时间")
    related_academic_id = Column(BigInteger, comment="关联教务ID")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StudentPsychProfile(Base):
    __tablename__ = "student_psych_profile"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(BigInteger, unique=True, nullable=False, comment="学生ID")
    latest_emotion_tag = Column(String(50), comment="情绪标签")
    emotion_score = Column(Integer, comment="情绪分值")
    last_interaction_time = Column(DateTime, comment="最近交互")
    total_interaction_count = Column(Integer, default=0, comment="交互次数")
    emotion_history = Column(JSON, comment="情绪历史")
    risk_level = Column(String(20), default="正常", comment="风险等级")
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class StudentPsychAlert(Base):
    __tablename__ = "student_psych_alert"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(BigInteger, nullable=False, comment="学生ID")
    trigger_source = Column(String(30), nullable=False, comment="触发来源")
    trigger_reason = Column(Text, nullable=False, comment="触发原因")
    risk_level = Column(String(20), nullable=False, comment="风险等级")
    status = Column(String(20), nullable=False, default="未处理", comment="状态")
    teacher_id = Column(BigInteger, comment="负责老师")
    handle_comment = Column(Text, comment="处理备注")
    handle_time = Column(DateTime, comment="处理时间")
    chat_session_id = Column(BigInteger, comment="关联会话")
    create_time = Column(DateTime, server_default=func.now())


class StudentFeedbackTicket(Base):
    __tablename__ = "student_feedback_ticket"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(BigInteger, nullable=False, comment="学生ID")
    category = Column(String(50), nullable=False, comment="分类")
    priority = Column(String(20), nullable=False, default="普通", comment="优先级")
    title = Column(String(200), nullable=False, comment="标题")
    content = Column(Text, nullable=False, comment="内容")
    ai_summary = Column(Text, comment="AI摘要")
    status = Column(String(20), nullable=False, default="待处理", comment="状态")
    handler_id = Column(BigInteger, comment="处理人")
    solution = Column(Text, comment="解决方案")
    satisfaction = Column(Integer, comment="满意度")
    is_notified = Column(SmallInteger, default=0, comment="已通知")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    solve_time = Column(DateTime, comment="解决时间")


class StudentScore(Base):
    __tablename__ = "student_score"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(BigInteger, nullable=False, comment="学生ID")
    course_name = Column(String(100), nullable=False, comment="课程")
    score = Column(DECIMAL(5, 2), nullable=False, comment="成绩")
    grade_level = Column(String(20), comment="等级")
    semester = Column(String(50), comment="学期")
    exam_type = Column(String(50), comment="考试类型")
    remark = Column(String(500), comment="备注")
    create_by = Column(BigInteger, comment="录入人")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class AcademicCalendar(Base):
    __tablename__ = "academic_calendar"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="标题")
    type = Column(String(30), nullable=False, comment="类型")
    description = Column(Text, comment="描述")
    event_time = Column(DateTime, nullable=False, comment="时间")
    remind_before = Column(Integer, comment="提前提醒(小时)")
    target_group = Column(String(50), comment="目标群体")
    country = Column(String(50), comment="国家")
    create_by = Column(BigInteger, comment="创建人")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(SmallInteger, default=0)


class ApplicationProgress(Base):
    __tablename__ = "application_progress"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(BigInteger, nullable=False, comment="学生ID")
    application_type = Column(String(50), nullable=False, comment="申请类型")
    target_school = Column(String(200), comment="目标学校")
    target_major = Column(String(200), comment="目标专业")
    current_stage = Column(String(50), nullable=False, comment="当前阶段")
    stage_progress = Column(Integer, default=0, comment="进度")
    stages_detail = Column(JSON, comment="阶段详情")
    expected_complete_date = Column(Date, comment="预计完成")
    status = Column(String(20), nullable=False, default="进行中", comment="状态")
    remark = Column(Text, comment="备注")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
