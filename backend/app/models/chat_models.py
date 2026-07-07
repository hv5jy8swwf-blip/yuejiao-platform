from sqlalchemy import Column, BigInteger, String, DateTime, Text, Integer, SmallInteger, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class ChatSession(Base):
    __tablename__ = "chat_session"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(String(64), unique=True, nullable=False, comment="会话ID")
    user_type = Column(String(20), nullable=False, comment="用户类型")
    user_id = Column(BigInteger, comment="用户ID")
    agent_type = Column(String(50), default="customer_service", comment="Agent类型")
    title = Column(String(200), comment="会话标题")
    message_count = Column(Integer, default=0, comment="消息数")
    last_message_time = Column(DateTime, comment="最后消息时间")
    create_time = Column(DateTime, server_default=func.now())


class ChatMessage(Base):
    __tablename__ = "chat_message"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(BigInteger, nullable=False, comment="会话ID")
    role = Column(String(20), nullable=False, comment="角色")
    content = Column(Text, nullable=False, comment="内容")
    intent = Column(String(50), comment="意图")
    metadata_ = Column("metadata", JSON, comment="元数据")
    is_psych_analyzed = Column(SmallInteger, default=0, comment="是否已心理分析")
    create_time = Column(DateTime, server_default=func.now())


class ChatKnowledgeDoc(Base):
    __tablename__ = "chat_knowledge_doc"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    doc_name = Column(String(200), nullable=False, comment="文档名称")
    doc_type = Column(String(20), nullable=False, comment="文档类型")
    category = Column(String(50), comment="分类")
    is_public = Column(SmallInteger, default=1, comment="是否公开：1公开/0内部")
    file_url = Column(String(500), comment="文件URL")
    chunk_count = Column(Integer, default=0, comment="切片数")
    status = Column(String(20), nullable=False, default="处理中", comment="状态")
    error_msg = Column(String(500), comment="错误信息")
    create_by = Column(BigInteger, comment="创建人")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(SmallInteger, default=0)


class ChatKnowledgeChunk(Base):
    __tablename__ = "chat_knowledge_chunk"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    doc_id = Column(BigInteger, nullable=False, comment="文档ID")
    chunk_index = Column(Integer, nullable=False, comment="切片序号")
    content = Column(Text, nullable=False, comment="内容")
    vector_id = Column(String(100), comment="向量ID")
    create_time = Column(DateTime, server_default=func.now())


class ChatFaq(Base):
    __tablename__ = "chat_faq"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    question = Column(String(500), nullable=False, comment="问题")
    answer = Column(Text, nullable=False, comment="答案")
    category = Column(String(50), comment="分类")
    keywords = Column(String(500), comment="关键词")
    sort = Column(Integer, default=0, comment="排序")
    status = Column(String(10), nullable=False, default="正常", comment="状态")
    view_count = Column(Integer, default=0, comment="查看次数")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
