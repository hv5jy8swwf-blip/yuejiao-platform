from sqlalchemy import Column, BigInteger, String, DateTime, Text, Integer, SmallInteger, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class SysAgent(Base):
    __tablename__ = "sys_agent"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    agent_id = Column(String(50), unique=True, nullable=False, comment="标识")
    name = Column(String(100), nullable=False, comment="名称")
    icon = Column(String(20), nullable=False, default="🤖", comment="图标")
    gradient = Column(String(100), nullable=False, default="#06B6D4,#8B5CF6", comment="渐变色")
    welcome_message = Column(Text, comment="欢迎语")
    description = Column(String(200), comment="描述")
    system_prompt = Column(Text, comment="系统提示词")
    allowed_categories = Column(JSON, comment="知识库分类过滤")
    status = Column(String(10), nullable=False, default="正常", comment="状态")
    sort = Column(Integer, default=0, comment="排序")
    auto_analyze_psych = Column(SmallInteger, default=0, comment="是否自动分析学生心理")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
