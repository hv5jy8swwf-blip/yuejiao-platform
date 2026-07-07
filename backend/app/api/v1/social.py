from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.base import get_db
from app.core.security import require_user_id
from app.models.sys_user import SysUser
from app.models.social_models import UserFollow, ForumPost, ForumComment, ForumLike, PrivateMessage, UserFeed
from app.schemas.social import FriendRequest, PostCreate, PostUpdate, CommentCreate, MessageSend, FeedCreate
from app.schemas.common import Response

router = APIRouter(tags=["社区"])


# ===== 好友系统 =====

@router.post("/friends/request", response_model=Response)
def request_friend(req: FriendRequest, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    if req.friend_id == uid:
        raise HTTPException(status_code=400, detail="不能添加自己为好友")
    existing = db.query(UserFollow).filter(
        ((UserFollow.user_id == uid) & (UserFollow.friend_id == req.friend_id)) |
        ((UserFollow.user_id == req.friend_id) & (UserFollow.friend_id == uid)),
    ).first()
    if existing:
        if existing.status == "accepted":
            raise HTTPException(status_code=400, detail="已经是好友")
        elif existing.status == "pending":
            if existing.user_id == uid:
                raise HTTPException(status_code=400, detail="已发送过好友申请，请等待对方确认")
            else:
                existing.status = "accepted"
                db.commit()
                return Response(message="已同意好友申请")
        else:
            existing.status = "pending"
            existing.remark = req.remark
            db.commit()
            return Response(message="好友申请已重新发送")
    friend = db.query(SysUser).filter(SysUser.id == req.friend_id, SysUser.is_deleted == 0).first()
    if not friend:
        raise HTTPException(status_code=404, detail="用户不存在")
    db.add(UserFollow(user_id=uid, friend_id=req.friend_id, status="pending", remark=req.remark))
    db.commit()
    return Response(message="好友申请已发送")


@router.post("/friends/accept", response_model=Response)
def accept_friend(req: FriendRequest, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    follow = db.query(UserFollow).filter(
        UserFollow.user_id == req.friend_id, UserFollow.friend_id == uid,
        UserFollow.status == "pending",
    ).first()
    if not follow:
        raise HTTPException(status_code=404, detail="未找到好友申请")
    follow.status = "accepted"
    db.commit()
    return Response(message="已同意好友请求")


@router.post("/friends/reject", response_model=Response)
def reject_friend(req: FriendRequest, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    follow = db.query(UserFollow).filter(
        UserFollow.user_id == req.friend_id, UserFollow.friend_id == uid,
        UserFollow.status == "pending",
    ).first()
    if not follow:
        raise HTTPException(status_code=404, detail="未找到好友申请")
    db.delete(follow)
    db.commit()
    return Response(message="已拒绝好友请求")


@router.delete("/friends/{friend_id}", response_model=Response)
def remove_friend(friend_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    follow = db.query(UserFollow).filter(
        ((UserFollow.user_id == uid) & (UserFollow.friend_id == friend_id)) |
        ((UserFollow.user_id == friend_id) & (UserFollow.friend_id == uid)),
        UserFollow.status == "accepted",
    ).first()
    if not follow:
        raise HTTPException(status_code=404, detail="好友关系不存在")
    db.delete(follow)
    db.commit()
    return Response(message="已删除好友")


# ===== 论坛 =====

@router.get("/forum/posts", response_model=Response)
def list_posts(
    page: int = 1, page_size: int = 20, category: Optional[str] = None,
    keyword: Optional[str] = None, sort: str = "latest",
    db: Session = Depends(get_db), uid: int = Depends(require_user_id),
):
    q = db.query(ForumPost).filter(ForumPost.is_deleted == 0, ForumPost.status == "published")
    if category:
        q = q.filter(ForumPost.category == category)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(ForumPost.title.like(like) | ForumPost.content.like(like))
    total = q.count()
    if sort == "hot":
        q = q.order_by(ForumPost.like_count.desc(), ForumPost.comment_count.desc(), ForumPost.create_time.desc())
    else:
        q = q.order_by(ForumPost.is_top.desc(), ForumPost.create_time.desc())
    posts = q.offset((page - 1) * page_size).limit(page_size).all()
    user_ids = {p.user_id for p in posts}
    users = {u.id: u for u in db.query(SysUser).filter(SysUser.id.in_(user_ids)).all()}
    liked_post_ids = {l.post_id for l in db.query(ForumLike).filter(
        ForumLike.user_id == uid, ForumLike.post_id.in_({p.id for p in posts})).all()}
    return Response(data={
        "total": total, "page": page, "page_size": page_size, "list": [{
            "id": p.id, "title": p.title, "content": p.content[:200],
            "category": p.category, "tags": p.tags, "view_count": p.view_count,
            "like_count": p.like_count, "comment_count": p.comment_count,
            "is_top": p.is_top, "is_essence": p.is_essence,
            "create_time": p.create_time.isoformat() if p.create_time else None,
            "user": {"id": users[p.user_id].id if p.user_id in users else 0,
                     "real_name": users[p.user_id].real_name if p.user_id in users else "未知",
                     "avatar": users[p.user_id].avatar if p.user_id in users else None},
            "is_liked": p.id in liked_post_ids,
        } for p in posts]
    })


@router.get("/forum/posts/{post_id}", response_model=Response)
def get_post(post_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id, ForumPost.is_deleted == 0).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    post.view_count = (post.view_count or 0) + 1
    user = db.query(SysUser).filter(SysUser.id == post.user_id).first()
    is_liked = db.query(ForumLike).filter(
        ForumLike.post_id == post_id, ForumLike.user_id == uid).first() is not None
    comments = db.query(ForumComment).filter(
        ForumComment.post_id == post_id, ForumComment.is_deleted == 0,
    ).order_by(ForumComment.create_time.asc()).all()
    comment_user_ids = {c.user_id for c in comments}
    comment_users = {u.id: u for u in db.query(SysUser).filter(SysUser.id.in_(comment_user_ids)).all()}
    db.commit()
    return Response(data={
        "id": post.id, "title": post.title, "content": post.content,
        "category": post.category, "tags": post.tags,
        "view_count": post.view_count, "like_count": post.like_count,
        "comment_count": post.comment_count, "is_top": post.is_top,
        "is_essence": post.is_essence, "status": post.status,
        "create_time": post.create_time.isoformat() if post.create_time else None,
        "update_time": post.update_time.isoformat() if post.update_time else None,
        "user": {"id": user.id if user else 0,
                 "real_name": user.real_name if user else "未知",
                 "avatar": user.avatar if user else None},
        "is_liked": is_liked,
        "comments": [{
            "id": c.id, "content": c.content, "parent_id": c.parent_id,
            "like_count": c.like_count,
            "create_time": c.create_time.isoformat() if c.create_time else None,
            "user": {"id": comment_users[c.user_id].id if c.user_id in comment_users else 0,
                     "real_name": comment_users[c.user_id].real_name if c.user_id in comment_users else "未知",
                     "avatar": comment_users[c.user_id].avatar if c.user_id in comment_users else None},
        } for c in comments],
    })


@router.post("/forum/posts", response_model=Response)
def create_post(req: PostCreate, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    post = ForumPost(
        user_id=uid, title=req.title, content=req.content,
        category=req.category or "闲聊", tags=req.tags,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return Response(data={"id": post.id}, message="发布成功")


@router.put("/forum/posts/{post_id}", response_model=Response)
def update_post(post_id: int, req: PostUpdate, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id, ForumPost.is_deleted == 0).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    if post.user_id != uid:
        raise HTTPException(status_code=403, detail="无权修改")
    if req.title is not None:
        post.title = req.title
    if req.content is not None:
        post.content = req.content
    if req.category is not None:
        post.category = req.category
    if req.tags is not None:
        post.tags = req.tags
    if req.status is not None:
        post.status = req.status
    db.commit()
    return Response(message="更新成功")


@router.delete("/forum/posts/{post_id}", response_model=Response)
def delete_post(post_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id, ForumPost.is_deleted == 0).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    if post.user_id != uid:
        raise HTTPException(status_code=403, detail="无权删除")
    post.is_deleted = 1
    db.commit()
    return Response(message="删除成功")


@router.post("/forum/posts/{post_id}/like", response_model=Response)
def toggle_like(post_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id, ForumPost.is_deleted == 0).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    existing = db.query(ForumLike).filter(
        ForumLike.post_id == post_id, ForumLike.user_id == uid).first()
    if existing:
        db.delete(existing)
        post.like_count = max(0, (post.like_count or 0) - 1)
        db.commit()
        return Response(data={"liked": False, "like_count": post.like_count}, message="已取消点赞")
    else:
        db.add(ForumLike(post_id=post_id, user_id=uid))
        post.like_count = (post.like_count or 0) + 1
        db.commit()
        return Response(data={"liked": True, "like_count": post.like_count}, message="点赞成功")


@router.get("/forum/categories", response_model=Response)
def list_categories(db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    from sqlalchemy import func
    rows = db.query(ForumPost.category, func.count(ForumPost.id)).filter(
        ForumPost.is_deleted == 0, ForumPost.status == "published",
    ).group_by(ForumPost.category).all()
    all_cats = ["留学交流", "学习分享", "生活日常", "求助答疑", "闲聊"]
    data = {cat: 0 for cat in all_cats}
    for cat, cnt in rows:
        data[cat] = cnt
    return Response(data=[{"category": k, "count": v} for k, v in data.items()])


# ===== 评论 =====

@router.post("/forum/posts/{post_id}/comments", response_model=Response)
def create_comment(post_id: int, req: CommentCreate, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id, ForumPost.is_deleted == 0).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    comment = ForumComment(post_id=post_id, user_id=uid, content=req.content, parent_id=req.parent_id)
    db.add(comment)
    post.comment_count = (post.comment_count or 0) + 1
    db.commit()
    db.refresh(comment)
    return Response(data={"id": comment.id}, message="评论成功")


@router.delete("/forum/comments/{comment_id}", response_model=Response)
def delete_comment(comment_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    comment = db.query(ForumComment).filter(ForumComment.id == comment_id, ForumComment.is_deleted == 0).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")
    if comment.user_id != uid:
        raise HTTPException(status_code=403, detail="无权删除")
    comment.is_deleted = 1
    post = db.query(ForumPost).filter(ForumPost.id == comment.post_id).first()
    if post:
        post.comment_count = max(0, (post.comment_count or 0) - 1)
    db.commit()
    return Response(message="删除成功")


@router.get("/forum/my-posts", response_model=Response)
def my_posts(page: int = 1, page_size: int = 20, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    q = db.query(ForumPost).filter(ForumPost.user_id == uid, ForumPost.is_deleted == 0)
    total = q.count()
    posts = q.order_by(ForumPost.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={
        "total": total, "page": page, "page_size": page_size, "list": [{
            "id": p.id, "title": p.title, "category": p.category,
            "like_count": p.like_count, "comment_count": p.comment_count,
            "view_count": p.view_count, "status": p.status,
            "create_time": p.create_time.isoformat() if p.create_time else None,
        } for p in posts]
    })


# ===== 私信 =====

@router.post("/messages/send", response_model=Response)
def send_message(req: MessageSend, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    if req.receiver_id == uid:
        raise HTTPException(status_code=400, detail="不能给自己发消息")
    receiver = db.query(SysUser).filter(SysUser.id == req.receiver_id, SysUser.is_deleted == 0).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="用户不存在")
    msg = PrivateMessage(sender_id=uid, receiver_id=req.receiver_id, content=req.content)
    db.add(msg)
    db.commit()
    return Response(data={"id": msg.id}, message="发送成功")


@router.get("/messages/conversation/{friend_id}", response_model=Response)
def get_conversation(friend_id: int, page: int = 1, page_size: int = 50,
                     db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    q = db.query(PrivateMessage).filter(
        ((PrivateMessage.sender_id == uid) & (PrivateMessage.receiver_id == friend_id)) |
        ((PrivateMessage.sender_id == friend_id) & (PrivateMessage.receiver_id == uid)),
    ).order_by(PrivateMessage.create_time.desc())
    total = q.count()
    messages = q.offset((page - 1) * page_size).limit(page_size).all()
    # Mark incoming messages as read
    db.query(PrivateMessage).filter(
        PrivateMessage.sender_id == friend_id, PrivateMessage.receiver_id == uid,
        PrivateMessage.is_read == False,
    ).update({"is_read": True})
    db.commit()
    return Response(data={
        "total": total, "page": page, "page_size": page_size, "list": [{
            "id": m.id, "sender_id": m.sender_id, "receiver_id": m.receiver_id,
            "content": m.content, "is_read": m.is_read,
            "create_time": m.create_time.isoformat() if m.create_time else None,
        } for m in reversed(messages)]
    })


@router.get("/messages/unread-count", response_model=Response)
def unread_count(db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    count = db.query(PrivateMessage).filter(
        PrivateMessage.receiver_id == uid, PrivateMessage.is_read == False,
    ).count()
    return Response(data={"count": count})


# ===== 个人动态 =====

@router.post("/feed/publish", response_model=Response)
def publish_feed(req: FeedCreate, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    feed = UserFeed(user_id=uid, content=req.content, images=req.images)
    db.add(feed)
    db.commit()
    return Response(data={"id": feed.id}, message="发布成功")


@router.get("/feed/list", response_model=Response)
def list_feed(page: int = 1, page_size: int = 20, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    friend_ids = [f.friend_id for f in db.query(UserFollow).filter(
        UserFollow.user_id == uid, UserFollow.status == "accepted").all()]
    friend_ids.append(uid)  # include own posts
    q = db.query(UserFeed).filter(
        UserFeed.user_id.in_(friend_ids), UserFeed.is_deleted == 0,
    ).order_by(UserFeed.create_time.desc())
    total = q.count()
    feeds = q.offset((page - 1) * page_size).limit(page_size).all()
    user_ids = {f.user_id for f in feeds}
    users = {u.id: u for u in db.query(SysUser).filter(SysUser.id.in_(user_ids)).all()}
    return Response(data={
        "total": total, "page": page, "page_size": page_size, "list": [{
            "id": f.id, "content": f.content, "images": f.images,
            "create_time": f.create_time.isoformat() if f.create_time else None,
            "user": {"id": users[f.user_id].id if f.user_id in users else 0,
                     "real_name": users[f.user_id].real_name if f.user_id in users else "未知",
                     "avatar": users[f.user_id].avatar if f.user_id in users else None},
        } for f in feeds]
    })


@router.delete("/feed/{feed_id}", response_model=Response)
def delete_feed(feed_id: int, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    feed = db.query(UserFeed).filter(UserFeed.id == feed_id, UserFeed.is_deleted == 0).first()
    if not feed:
        raise HTTPException(status_code=404, detail="动态不存在")
    if feed.user_id != uid:
        raise HTTPException(status_code=403, detail="无权删除")
    feed.is_deleted = 1
    db.commit()
    return Response(message="删除成功")
