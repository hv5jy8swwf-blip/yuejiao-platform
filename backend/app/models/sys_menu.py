from sqlalchemy import Column, BigInteger, String, DateTime, Integer, SmallInteger
from sqlalchemy.sql import func
from app.db.base import Base


class SysMenu(Base):
    __tablename__ = "sys_menu"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    menu_name = Column(String(50), nullable=False, comment="菜单名称")
    path = Column(String(200), comment="路由路径")
    component = Column(String(255), comment="组件路径")
    perms = Column(String(100), comment="权限标识")
    icon = Column(String(50), comment="图标")
    sort = Column(Integer, nullable=False, default=0, comment="排序")
    parent_id = Column(BigInteger, nullable=False, default=0, comment="父菜单ID")
    menu_type = Column(String(10), nullable=False, comment="类型：catalog/menu/button")
    visible = Column(SmallInteger, nullable=False, default=1, comment="是否显示")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
