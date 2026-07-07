from sqlalchemy import Column, BigInteger, String, DateTime, Text, Integer, SmallInteger, UniqueConstraint, Boolean, JSON
from sqlalchemy.sql import func
from app.db.base import Base


class PrivateMessage(Base):
    __tablename__ = "private_message"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    sender_id = Column(BigInteger, nullable=False, comment="发送者用户ID")
    receiver_id = Column(BigInteger, nullable=False, comment="接收者用户ID")
    content = Column(Text, nullable=False, comment="消息内容")
    is_read = Column(Boolean, default=False, comment="是否已读")
    create_time = Column(DateTime, server_default=func.now())


class UserFeed(Base):
    __tablename__ = "user_feed"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, comment="用户ID")
    content = Column(Text, nullable=False, comment="动态内容")
    images = Column(JSON, comment="图片列表")
    create_time = Column(DateTime, server_default=func.now())
    is_deleted = Column(SmallInteger, default=0)


class UserFollow(Base):
    __tablename__ = "user_follow"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, comment="用户ID")
    friend_id = Column(BigInteger, nullable=False, comment="好友ID")
    status = Column(String(20), nullable=False, default="pending", comment="状态: pending/accepted/blocked")
    remark = Column(String(200), comment="备注")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ForumPost(Base):
    __tablename__ = "forum_post"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False, comment="作者用户ID")
    title = Column(String(200), nullable=False, comment="标题")
    content = Column(Text, nullable=False, comment="内容")
    category = Column(String(50), nullable=False, default="闲聊", comment="分类: 留学交流/学习分享/生活日常/求助答疑/闲聊")
    tags = Column(String(200), comment="标签(逗号分隔)")
    view_count = Column(Integer, default=0, comment="阅读量")
    like_count = Column(Integer, default=0, comment="点赞数")
    comment_count = Column(Integer, default=0, comment="评论数")
    is_top = Column(SmallInteger, default=0, comment="是否置顶")
    is_essence = Column(SmallInteger, default=0, comment="是否精华")
    status = Column(String(20), nullable=False, default="published", comment="状态: published/draft")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(SmallInteger, default=0)


class ForumComment(Base):
    __tablename__ = "forum_comment"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    post_id = Column(BigInteger, nullable=False, comment="帖子ID")
    user_id = Column(BigInteger, nullable=False, comment="评论用户ID")
    content = Column(Text, nullable=False, comment="评论内容")
    parent_id = Column(BigInteger, comment="回复的评论ID")
    like_count = Column(Integer, default=0, comment="点赞数")
    create_time = Column(DateTime, server_default=func.now())
    is_deleted = Column(SmallInteger, default=0)


class ForumLike(Base):
    __tablename__ = "forum_like"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    post_id = Column(BigInteger, nullable=False, comment="帖子ID")
    user_id = Column(BigInteger, nullable=False, comment="用户ID")
    create_time = Column(DateTime, server_default=func.now())

    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uk_post_user"),)
