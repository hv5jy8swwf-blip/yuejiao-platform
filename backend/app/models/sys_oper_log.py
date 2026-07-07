from sqlalchemy import Column, BigInteger, String, DateTime, Text, SmallInteger
from sqlalchemy.sql import func
from app.db.base import Base


class SysOperLog(Base):
    __tablename__ = "sys_oper_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    module = Column(String(50), comment="模块名")
    operation = Column(String(50), comment="操作类型")
    method = Column(String(200), comment="请求方法")
    request_params = Column(Text, comment="请求参数")
    response_result = Column(Text, comment="返回结果")
    oper_user = Column(String(50), comment="操作人")
    oper_ip = Column(String(50), comment="操作IP")
    status = Column(SmallInteger, default=1, comment="状态")
    error_msg = Column(Text, comment="错误信息")
    cost_time = Column(BigInteger, comment="耗时(ms)")
    oper_time = Column(DateTime, server_default=func.now(), comment="操作时间")
