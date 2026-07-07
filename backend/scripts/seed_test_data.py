"""往数据库中插入社交模块测试数据"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.base import SessionLocal
from app.models.sys_user import SysUser
from app.models.student_models import Student
from app.models.social_models import UserFollow, ForumPost, ForumComment, ForumLike
from app.core.security import get_password_hash
from datetime import datetime, timedelta
import random

# ---------- helpers ----------
now = datetime.now()
CATEGORIES = ["留学交流", "学习分享", "生活日常", "求助答疑", "闲聊"]

def make_post(uid, title, content, cat, tags="", view=0, likes=0, comments=0,
              is_top=0, is_essence=0, days_ago=0):
    dt = now - timedelta(days=days_ago, hours=random.randint(0, 23))
    return ForumPost(
        user_id=uid, title=title, content=content, category=cat, tags=tags,
        view_count=view, like_count=likes, comment_count=comments,
        is_top=is_top, is_essence=is_essence, status="published",
        create_time=dt, update_time=dt,
    )

def make_comment(pid, uid, content, days_ago=0):
    dt = now - timedelta(days=days_ago, hours=random.randint(0, 23))
    return ForumComment(post_id=pid, user_id=uid, content=content, create_time=dt)

# ---------- main ----------
db = SessionLocal()

try:
    # 1. 确保 Student 表有记录
    existing_student_ids = {s.user_id for s in db.query(Student).filter(Student.is_deleted == 0).all()}
    student_users = db.query(SysUser).filter(
        SysUser.user_type == "STUDENT", SysUser.is_deleted == 0).all()
    for u in student_users:
        if u.id not in existing_student_ids:
            db.add(Student(
                student_no=f"S{now.strftime('%Y%m%d')}{random.randint(1000,9999)}",
                real_name=u.real_name or u.username,
                phone=u.phone, email=u.email,
                user_id=u.id, status="在读",
                gender=random.choice(["男","女"]),
                education=random.choice(["高中","大专","本科"]),
                target_country=random.choice(["新加坡","德国"]),
                project_type=random.choice(["双元制","留学","语言培训"]),
                enrollment_date=now.date() - timedelta(days=random.randint(30, 365)),
            ))
    db.flush()

    # 2. 创建更多测试用户
    test_users_data = [
        ("小王", "STUDENT"), ("小李", "STUDENT"), ("小张", "STUDENT"),
        ("小刘", "STUDENT"), ("小陈", "STUDENT"), ("小赵", "STUDENT"),
        ("周老师", "EMPLOYEE"), ("吴老师", "EMPLOYEE"),
    ]
    test_user_map = {}
    for name, utype in test_users_data:
        existing = db.query(SysUser).filter(SysUser.username == name).first()
        if existing:
            test_user_map[name] = existing
            continue
        u = SysUser(
            username=name, real_name=name,
            password_hash=get_password_hash("123456"),
            user_type=utype, status="正常", phone=f"138{random.randint(10000000,99999999)}",
            email=f"{name}@test.com",
        )
        db.add(u)
        db.flush()
        test_user_map[name] = u
        if utype == "STUDENT":
            db.add(Student(
                student_no=f"S{now.strftime('%Y%m%d')}{random.randint(1000,9999)}",
                real_name=name, user_id=u.id, status="在读",
                gender=random.choice(["男","女"]),
                education=random.choice(["高中","大专","本科"]),
                target_country=random.choice(["新加坡","德国"]),
                project_type=random.choice(["双元制","留学","语言培训"]),
                enrollment_date=now.date() - timedelta(days=random.randint(30, 365)),
            ))
    db.flush()

    # 3. 好友关系 (user_follow)
    if db.query(UserFollow).count() == 0:
        all_uids = [u.id for u in db.query(SysUser).filter(SysUser.is_deleted == 0).all()
                     if u.user_type != "ADMIN"]
        pairs = set()
        for _ in range(min(15, len(all_uids) * 2)):
            a, b = random.sample(all_uids, 2)
            if a == b or (a, b) in pairs or (b, a) in pairs:
                continue
            pairs.add((a, b))
            status = "accepted" if random.random() < 0.7 else "pending"
            db.add(UserFollow(user_id=a, friend_id=b, status=status,
                              create_time=now - timedelta(days=random.randint(1, 30))))
        db.flush()

    # 4. 论坛帖子
    if db.query(ForumPost).count() == 0:
        all_uids = [u.id for u in db.query(SysUser).filter(SysUser.is_deleted == 0).all()
                     if u.user_type != "ADMIN"]
        posts_data = [
            ("德国双元制留学需要什么条件？", "我今年高中毕业，想去德国读双元制，请问需要什么条件？有没有语言要求？", "留学交流", "德国,双元制", 128, 15, 6, 0, 1, 10),
            ("新加坡留学费用大概多少？", "请问各位学长学姐，去新加坡留学一年大概需要多少钱？学费和生活费分别多少？", "留学交流", "新加坡,费用", 95, 12, 4, 0, 0, 8),
            ("雅思7分备考经验分享", "备考三个月，从5.5到7分，分享一下我的备考计划和资料推荐。", "学习分享", "雅思,备考", 210, 32, 8, 1, 1, 5),
            ("每天背100个单词的技巧", "用了这个方法，背单词效率提高了一倍，分享给大家。", "学习分享", "单词,英语", 67, 8, 3, 0, 0, 3),
            ("今天去参加了留学讲座", "学校举办的留学讲座，讲了很多关于德国和新加坡留学的内容，收获满满！", "生活日常", "讲座,留学", 45, 6, 2, 0, 0, 1),
            ("周末一起去图书馆学习吗？", "有同学周末想去图书馆一起学习的吗？可以组队~", "生活日常", "图书馆,学习", 32, 4, 5, 0, 0, 2),
            ("求助：签证材料怎么准备？", "准备去新加坡留学，签证材料好复杂，有没有攻略？", "求助答疑", "签证,新加坡", 156, 20, 10, 0, 1, 6),
            ("德语零基础怎么开始学？", "想去德国留学，但德语完全零基础，应该从哪里开始学？", "求助答疑", "德语,零基础", 89, 14, 7, 0, 0, 4),
            ("大家好！新人报道~", "刚加入这个平台，希望和大家多多交流留学经验！", "闲聊", "新人", 23, 3, 2, 0, 0, 0),
            ("今天食堂的饭菜不错", "今天的红烧肉很好吃，推荐大家去尝试！", "闲聊", "食堂,美食", 18, 2, 1, 0, 0, 0),
        ]
        posts = []
        for i, (title, content, cat, tags, view, likes, comments, top, essence, days) in enumerate(posts_data):
            uid = random.choice(all_uids)
            p = make_post(uid, title, content, cat, tags, view, likes, comments, top, essence, days)
            posts.append(p)
        db.add_all(posts)
        db.flush()

        # 5. 评论
        pids = [p.id for p in posts]
        all_uids_local = [u.id for u in db.query(SysUser).filter(SysUser.is_deleted == 0).all()
                           if u.user_type != "ADMIN"]
        comments_data = [
            (pids[0], None, "需要德语B1以上，还要有国内高中毕业证，建议先读语言班。"),
            (pids[0], None, "双元制需要有企业接收，建议提前联系德国企业。"),
            (pids[1], None, "学费一年大概8-15万人民币，生活费看城市，建议准备15-20万。"),
            (pids[1], None, "可以申请奖学金，能减轻不少负担。"),
            (pids[2], None, "太厉害了！求分享资料！"),
            (pids[2], None, "同求资料，楼主好人一生平安！"),
            (pids[2], None, "这个方法真的有用，我也在试。"),
            (pids[3], None, "今天开始试试你的方法！"),
            (pids[6], None, "签证材料清单官网上有，建议按清单准备。"),
            (pids[6], None, "建议找专业的中介帮忙，省时省力。"),
            (pids[7], None, "推荐Duolingo和Nicos Weg，适合零基础。"),
            (pids[7], None, "可以先从A1开始学，B1大概要半年到一年。"),
        ]
        comment_objs = []
        for pid, parent_id, content in comments_data:
            uid = random.choice(all_uids_local)
            c = ForumComment(post_id=pid, user_id=uid, content=content,
                             parent_id=parent_id,
                             create_time=now - timedelta(days=random.randint(0, 7)))
            comment_objs.append(c)
        db.add_all(comment_objs)
        db.flush()

        # 6. 点赞
        all_uids_local = [u.id for u in db.query(SysUser).filter(SysUser.is_deleted == 0).all()
                           if u.user_type != "ADMIN"]
        like_keys = set()
        for pid in pids:
            likers = random.sample(all_uids_local, min(random.randint(1, 4), len(all_uids_local)))
            for uid in likers:
                if (pid, uid) not in like_keys:
                    like_keys.add((pid, uid))
                    db.add(ForumLike(post_id=pid, user_id=uid,
                                     create_time=now - timedelta(days=random.randint(0, 7))))
        db.flush()

    db.commit()
    s = lambda: db.query  # shorthand
    print("[OK] Test data inserted!")
    print(f"  Users: {db.query(SysUser).filter(SysUser.is_deleted == 0).count()}")
    print(f"  Students: {db.query(Student).filter(Student.is_deleted == 0).count()}")
    print(f"  Follows: {db.query(UserFollow).count()}")
    print(f"  Posts: {db.query(ForumPost).filter(ForumPost.is_deleted == 0).count()}")
    print(f"  Comments: {db.query(ForumComment).filter(ForumComment.is_deleted == 0).count()}")
    print(f"  Likes: {db.query(ForumLike).count()}")

except Exception as e:
    db.rollback()
    print(f"[ERR] {e}")
    raise
finally:
    db.close()
