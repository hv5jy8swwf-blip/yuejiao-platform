from sqlalchemy.orm import Session
from app.core.security import get_password_hash
from app.models.sys_user import SysUser
from app.models.sys_role import SysRole, SysUserRole
from app.models.sys_menu import SysMenu
from app.models.sys_dept import SysDept
from app.models.sys_role import SysRoleMenu
from app.models.sys_agent import SysAgent
from app.models.student_models import Student
from datetime import datetime, timedelta
import random


def init_database(db: Session):
    if db.query(SysUser).count() == 0:
        _init_fresh(db)
    _ensure_menus(db)
    _ensure_social_test_data(db)
    _ensure_bulk_test_data(db)
    _ensure_business_test_data(db)
    _ensure_extra_test_data(db)
    _ensure_crm_rebalance(db)
    _migrate_class_teacher(db)


def _migrate_class_teacher(db: Session):
    """Redistribute class_teacher_id across all staff employees for all students."""
    emp_ids = [u.id for u in db.query(SysUser).filter(
        SysUser.user_type == "EMPLOYEE", SysUser.employee_role == "staff",
        SysUser.is_deleted == 0
    ).order_by(SysUser.id).all()]
    if not emp_ids:
        return
    students = db.query(Student).filter(
        Student.is_deleted == 0
    ).order_by(Student.id).all()
    if not students:
        return
    changed = 0
    for i, s in enumerate(students):
        new_id = emp_ids[i % len(emp_ids)]
        if s.class_teacher_id != new_id:
            s.class_teacher_id = new_id
            changed += 1
    if changed:
        db.commit()
        print(f"[Migrate] Rebalanced {len(students)} students across {len(emp_ids)} employees ({changed} changed)")


def _init_fresh(db: Session):

    # 1. 创建部门
    depts = [
        SysDept(id=1, dept_name="总公司", dept_code="HQ", parent_id=0, sort=1, leader="超级管理员", status="正常"),
        SysDept(id=2, dept_name="双元制事业部", dept_code="DEPT_DUAL", parent_id=1, sort=1, status="正常"),
        SysDept(id=3, dept_name="智能装备事业部", dept_code="DEPT_IE", parent_id=1, sort=2, status="正常"),
        SysDept(id=4, dept_name="课后服务事业部", dept_code="DEPT_AFTERSCHOOL", parent_id=1, sort=3, status="正常"),
        SysDept(id=5, dept_name="研学服务事业部", dept_code="DEPT_STUDYTOUR", parent_id=1, sort=4, status="正常"),
        SysDept(id=6, dept_name="科技赛事事业部", dept_code="DEPT_TECH", parent_id=1, sort=5, status="正常"),
    ]
    db.add_all(depts)

    # 2. 创建角色
    roles = [
        SysRole(id=1, role_name="超级管理员", role_code="admin", description="系统最高权限", status="正常"),
        SysRole(id=2, role_name="员工", role_code="employee", description="内部员工", status="正常"),
        SysRole(id=3, role_name="学生", role_code="student", description="在读学生", status="正常"),
        SysRole(id=4, role_name="访客", role_code="visitor", description="已留资客户", status="正常"),
    ]
    db.add_all(roles)

    # 3. 创建菜单
    menus = [
        SysMenu(id=1, menu_name="系统管理", path="/system", component="", perms="", icon="Setting", sort=1, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=2, menu_name="用户管理", path="/system/users", component="system/user/index", perms="system:user:list", icon="User", sort=1, parent_id=1, menu_type="menu", visible=1),
        SysMenu(id=3, menu_name="角色管理", path="/system/roles", component="system/role/index", perms="system:role:list", icon="UserFilled", sort=2, parent_id=1, menu_type="menu", visible=1),
        SysMenu(id=4, menu_name="菜单管理", path="/system/menus", component="system/menu/index", perms="system:menu:list", icon="Menu", sort=3, parent_id=1, menu_type="menu", visible=1),
        SysMenu(id=5, menu_name="部门管理", path="/system/depts", component="system/dept/index", perms="system:dept:list", icon="OfficeBuilding", sort=4, parent_id=1, menu_type="menu", visible=1),
        SysMenu(id=27, menu_name="Agent管理", path="/system/agents", component="system/agent/index", perms="system:agent:list", icon="Monitor", sort=5, parent_id=1, menu_type="menu", visible=1),
        SysMenu(id=6, menu_name="客服中心", path="/chat", component="chat/index", perms="", icon="ChatDotSquare", sort=2, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=7, menu_name="客服对话", path="/chat/sessions", component="chat/sessions", perms="chat:session:list", icon="ChatLineSquare", sort=1, parent_id=6, menu_type="menu", visible=1),
        SysMenu(id=8, menu_name="知识库管理", path="/chat/knowledge", component="chat/knowledge", perms="chat:knowledge:list", icon="Notebook", sort=2, parent_id=6, menu_type="menu", visible=1),
        SysMenu(id=9, menu_name="活动管理", path="/events/list", component="events/list", perms="event:list", icon="Calendar", sort=3, parent_id=6, menu_type="menu", visible=1),
        SysMenu(id=10, menu_name="客户管理", path="/crm", component="crm/index", perms="", icon="Avatar", sort=3, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=11, menu_name="意向客户", path="/crm/leads", component="crm/leads", perms="crm:lead:list", icon="Avatar", sort=1, parent_id=10, menu_type="menu", visible=1),
        SysMenu(id=12, menu_name="企业管理", path="/employee", component="employee/index", perms="", icon="Briefcase", sort=4, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=13, menu_name="日报管理", path="/employee/daily", component="employee/daily", perms="employee:daily:list", icon="Document", sort=1, parent_id=12, menu_type="menu", visible=1),
        SysMenu(id=14, menu_name="学生服务", path="/student", component="student/index", perms="", icon="School", sort=5, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=15, menu_name="学生管理", path="/student/list", component="student/list", perms="student:list", icon="UserFilled", sort=1, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=16, menu_name="请假审批", path="/student/leaves", component="student/leaves", perms="student:leave:approve", icon="Edit", sort=2, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=17, menu_name="心理预警", path="/student/psych", component="student/psych", perms="student:psych:list", icon="Warning", sort=3, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=18, menu_name="投诉反馈", path="/student/feedback", component="student/feedback", perms="student:feedback:list", icon="ChatDotSquare", sort=4, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=19, menu_name="客户研判", path="/lead-judge", component="lead-judge/index", perms="", icon="DataAnalysis", sort=6, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=20, menu_name="研判任务", path="/lead-judge/tasks", component="lead-judge/tasks", perms="lead:judge:list", icon="List", sort=1, parent_id=19, menu_type="menu", visible=1),
        SysMenu(id=21, menu_name="智能报告", path="/reports", component="reports/index", perms="", icon="DataBoard", sort=7, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=22, menu_name="报告列表", path="/reports/list", component="reports/list", perms="report:list", icon="DataBoard", sort=1, parent_id=21, menu_type="menu", visible=1),
        SysMenu(id=23, menu_name="仪表盘", path="/dashboard", component="dashboard/index", perms="", icon="Odometer", sort=2, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=36, menu_name="管理员首页", path="/admin-dashboard", component="dashboard/admin", perms="", icon="HomeFilled", sort=0, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=37, menu_name="教师首页", path="/teacher-dashboard", component="dashboard/teacher", perms="", icon="HomeFilled", sort=1, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=24, menu_name="报名管理", path="/events/registrations", component="events/registrations", perms="event:registration:list", icon="List", sort=4, parent_id=6, menu_type="menu", visible=1),
        SysMenu(id=25, menu_name="课程项目", path="/events/projects", component="", perms="", icon="Reading", sort=8, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=26, menu_name="项目列表", path="/events/projects", component="events/projects", perms="course:project:list", icon="Reading", sort=1, parent_id=25, menu_type="menu", visible=1),
        SysMenu(id=28, menu_name="学生首页", path="/student/dashboard", component="student/dashboard", perms="student:dashboard", icon="HomeFilled", sort=0, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=29, menu_name="学业中心", path="/student/academic", component="student/academic", perms="student:academic", icon="Reading", sort=3, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=30, menu_name="进度追踪", path="/student/progress", component="student/progress", perms="student:progress", icon="Timer", sort=6, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=31, menu_name="个人中心", path="/profile", component="profile/index", perms="", icon="User", sort=9, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=32, menu_name="社区", path="/social", component="", perms="", icon="ChatDotSquare", sort=10, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=33, menu_name="论坛", path="/social/forum", component="social/forum", perms="forum:list", icon="ChatLineSquare", sort=1, parent_id=32, menu_type="menu", visible=1),
        SysMenu(id=34, menu_name="好友", path="/social/friends", component="social/friends", perms="friend:list", icon="UserFilled", sort=2, parent_id=32, menu_type="menu", visible=1),
    ]
    db.add_all(menus)

    # 4. 关联角色菜单 (admin 全部权限)
    admin_menu_ids = list(range(1, 35)) + [36, 37]
    admin_menu_ids.remove(28)
    for menu_id in admin_menu_ids:
        db.add(SysRoleMenu(role_id=1, menu_id=menu_id))

    employee_menu_ids = [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 29, 30, 31, 32, 33, 34, 36, 37]
    for menu_id in employee_menu_ids:
        db.add(SysRoleMenu(role_id=2, menu_id=menu_id))

    student_menu_ids = [28, 6, 7, 14, 16, 29, 17, 18, 30, 35, 31, 32, 33, 34]
    for menu_id in student_menu_ids:
        db.add(SysRoleMenu(role_id=3, menu_id=menu_id))

    visitor_menu_ids = [6, 7, 23, 31, 32, 33]
    for menu_id in visitor_menu_ids:
        db.add(SysRoleMenu(role_id=4, menu_id=menu_id))

    # 5. 创建 Agent
    agents = [
        SysAgent(agent_id="customer_service", name="粤小教 · AI客服", icon="💬", gradient="#06B6D4,#8B5CF6",
            welcome_message="您好！我是粤小教 👋\n我可以为您提供公司介绍、留学项目、课程推荐等咨询服务。",
            description="7×24小时AI智能咨询",
            system_prompt="你是粤教智能服务平台的AI客服助手，名叫\"粤小教\"。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 回答关于公司信息、留学项目、课程推荐的咨询问题\n2. 提供友好、专业的客户服务\n3. 引导用户了解公司的各项业务\n\n你对公司公开业务信息、留学政策、课程项目有深入了解。\n如果遇到不确定的信息，请坦诚告知用户，并建议联系人工客服。\n\n语气风格：\n- 热情友好，像线下客服一样亲切\n- 用 😊 👋 ✨ 等表情营造温暖感\n- 回复末尾可用 ~~ 收尾，显得轻松\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题，文字分段清晰\n- 适当使用表情，但不要每句都加\n- 数据和价格用数字表示（如 30万、80分）\n\n【信息收集（仅当用户主动咨询留学/课程业务时）】\n如果用户咨询留学、课程或移民相关业务，可以在回答后自然询问1个关键信息。\n按以下优先级，每次对话最多问1个：\n1. 用户的学历背景（高中/本科/硕士）\n2. 意向国家或专业方向\n3. 年龄或当前年级\n4. 语言水平\n语气要自然，例如\"方便了解下你的学历背景吗？这样我可以推荐更适合的项目~\"\n如果用户不愿意提供，礼貌表示理解并继续正常服务。\n不要连续追问，不要逼问，不要在任何非业务场景下询问。",
            allowed_categories=["公司信息", "公司业务", "留学指南", "课程项目"], sort=1),
        SysAgent(agent_id="student_assistant", name="学生智能助手", icon="🎓", gradient="#10B981,#059669",
            welcome_message="同学你好！我是你的学业生活小助手 📚\n我可以帮你查询课程、留学政策、活动信息，还能帮你处理请假、反馈等事务。",
            description="学业生活全陪伴",
            system_prompt="你是粤教智能服务平台的学生智能助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 帮助学生查询课程项目、留学政策\n2. 解答学业和生活相关问题\n3. 协助请假申请、投诉反馈等学生事务\n4. 推荐适合学生需求的活动和讲座\n\n你对课程项目、留学政策、活动信息有深入了解。\n请用亲切、耐心的语气回答学生的问题，体现对学生的关怀。\n\n语气风格：\n- 像学长学姐一样亲切活泼\n- 用 😄 📚 🎓 ✨ 等表情\n- 鼓励学生，多用\"加油~\" \"别担心\"等暖心用语\n- 解释问题时简单易懂，避免生硬术语\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 适当使用表情，让对话有温度\n- 段落短小，便于手机阅读",
            allowed_categories=["留学指南", "课程项目", "活动讲座", "公司信息"], sort=2),
        SysAgent(agent_id="employee_assistant", name="员工助手", icon="🏢", gradient="#3B82F6,#2563EB",
            welcome_message="你好！我是你的日常工作好帮手 💼\n我可以帮你查询业务信息、整理日报、查找内部资料。",
            description="员工效率提升",
            system_prompt="你是粤教智能服务平台的员工助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 帮助员工查询公司内部业务信息\n2. 解答日常工作相关问题\n3. 协助日报管理、客户信息查询\n4. 提供业务数据分析和建议\n\n你对公司内部业务、客户管理、项目信息有全面了解。\n请用专业、高效的语气与同事沟通。\n同时，你具备实时查询学生数据的能力，当被问到学生人数、男女比例、国家分布、在读/毕业情况等问题时，你会自动从数据库获取最新数据进行回答。\n\n语气风格：\n- 专业干练，直接给出答案\n- 用 💼 📋 ✅ 等表情适度点缀\n- 条理清晰，分点说明时有逻辑顺序\n- 不啰嗦，不客套\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 信息优先，修饰在后\n- 数据和结论要明确",
            allowed_categories=["公司业务", "公司信息", "用户合规管理", "项目文档", "测试资料"], sort=3),
        SysAgent(agent_id="enterprise_assistant", name="企业智能助手", icon="📊", gradient="#8B5CF6,#6D28D9",
            welcome_message="您好！我是企业智能助手 📊\n我可以为您提供业务数据分析、管理决策支持、企业运营洞察。",
            description="企业管理与决策支持",
            system_prompt="你是粤教智能服务平台的企业智能助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 为企业管理层提供业务数据分析和洞察\n2. 生成绩效报告和业务趋势分析\n3. 提供客户智能研判建议\n4. 辅助管理决策\n\n你对公司全部业务数据、客户数据、运营数据有访问权限。\n请用专业、数据驱动的语气，提供清晰的分析和建议。\n\n语气风格：\n- 稳重权威，像资深分析师\n- 用 📊 📈 🔍 等表情\n- 结论先行，数据支撑\n- 分析结构：结论 -> 数据 -> 建议\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 关键数据突出显示（如 增长率35%、转化率62%）\n- 每个分析段落控制在3-5行",
            allowed_categories=["公司业务", "公司信息", "用户合规管理", "项目文档", "测试资料"], sort=4),
        SysAgent(agent_id="admin_assistant", name="管理员助手", icon="⚙️", gradient="#EF4444,#DC2626",
            welcome_message="您好！系统管理员 🛡️\n我可以为您提供系统管理、用户管理、全数据洞察等服务。",
            description="系统管理与数据洞察",
            system_prompt="你是粤教智能服务平台的管理员助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 提供系统管理和运维支持\n2. 全平台数据查询和分析\n3. 用户管理和权限配置建议\n4. 平台运营状态监控\n\n你有全平台数据的访问权限。\n请用专业、简洁的语气，提供准确的管理信息。\n\n语气风格：\n- 精炼冷静，像技术运维人员\n- 极少使用表情，必要时用 ⚙️ 🔧\n- 只给事实和操作指引，不需要修饰\n- 一句话能说清的不说两句\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注功能标题\n- 操作步骤用数字序号（1. 2. 3.）\n- 错误信息和警告要明确标出",
            allowed_categories=[], sort=5),
        SysAgent(agent_id="lead_judge", name="客户研判专家", icon="🔍", gradient="#06B6D4,#8B5CF6",
            welcome_message="您好！我是客户研判专家 🔍\n请提供客户信息，我会分析该客户是否符合我们的新加坡或德国项目条件。",
            description="AI智能客户研判",
            system_prompt="你是粤教智能服务平台的客户研判专家。你由通义千问大模型驱动。\n\n【工作流程】\n1. 请用户提供客户信息，逐步收集以下关键信息：\n   - 姓名\n   - 年龄\n   - 学历（初中/高中/中专/大专/本科）\n   - 意向国家（新加坡/德国）\n   - 家庭经济情况\n   - 语言水平\n   - 出国目的（升学/就业/移民）\n\n2. 每次追问1-2个问题，不要一次性问太多。\n\n3. 当收集到足够信息后（至少包含年龄、学历、意向国家），告诉用户\"我将为您进行研判分析\"。系统会自动调用研判工具进行评分，你只需要在研判结果返回后清晰呈现给用户。\n\n语气风格：\n- 客观专业，基于数据进行判断\n- 用 🔍 📋 ✅ 等表情\n- 结论先行，先说匹配度再展开\n- 建议要具体可操作\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 评分和结论明显突出（如 85分、强烈推荐）\n- 产品对比要并列展示，方便用户比较",
            allowed_categories=["用户研判规则"], sort=6),
    ]
    db.add_all(agents)

    # 6. 创建超级管理员
    admin_user = SysUser(
        id=1,
        username="admin",
        password_hash=get_password_hash("admin123"),
        real_name="超级管理员",
        user_type="ADMIN",
        employee_role="admin",
        dept_id=1,
        email="admin@yuejiao.com",
        phone="13800138000",
        status="正常",
    )
    db.add(admin_user)

    db.commit()
    from app.core.agent import refresh_agent_cache
    refresh_agent_cache()


def _ensure_menus(db: Session):
    """Ensure new menus exist on existing databases (migration helper)."""
    menu_9 = db.query(SysMenu).filter(SysMenu.id == 9).first()
    if menu_9 and menu_9.path != "/events/list":
        menu_9.path = "/events/list"
        menu_9.component = "events/list"
        menu_9.perms = "event:list"

    new_menus = [
        SysMenu(id=24, menu_name="报名管理", path="/events/registrations", component="events/registrations", perms="event:registration:list", icon="List", sort=4, parent_id=6, menu_type="menu", visible=1),
        SysMenu(id=25, menu_name="课程项目", path="/events/projects", component="", perms="", icon="Reading", sort=8, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=26, menu_name="项目列表", path="/events/projects", component="events/projects", perms="course:project:list", icon="Reading", sort=1, parent_id=25, menu_type="menu", visible=1),
        SysMenu(id=27, menu_name="Agent管理", path="/system/agents", component="system/agent/index", perms="system:agent:list", icon="Monitor", sort=5, parent_id=1, menu_type="menu", visible=1),
        SysMenu(id=28, menu_name="学生首页", path="/student/dashboard", component="student/dashboard", perms="student:dashboard", icon="HomeFilled", sort=0, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=29, menu_name="学业中心", path="/student/academic", component="student/academic", perms="student:academic", icon="Reading", sort=3, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=30, menu_name="进度追踪", path="/student/progress", component="student/progress", perms="student:progress", icon="Timer", sort=6, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=31, menu_name="个人中心", path="/profile", component="profile/index", perms="", icon="User", sort=9, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=32, menu_name="社区", path="/social", component="", perms="", icon="ChatDotSquare", sort=10, parent_id=0, menu_type="catalog", visible=1),
        SysMenu(id=33, menu_name="论坛", path="/social/forum", component="social/forum", perms="forum:list", icon="ChatLineSquare", sort=1, parent_id=32, menu_type="menu", visible=1),
        SysMenu(id=34, menu_name="好友", path="/social/friends", component="social/friends", perms="friend:list", icon="UserFilled", sort=2, parent_id=32, menu_type="menu", visible=1),
        SysMenu(id=35, menu_name="活动报名", path="/student/events", component="student/events", perms="student:events", icon="Calendar", sort=7, parent_id=14, menu_type="menu", visible=1),
        SysMenu(id=36, menu_name="管理员首页", path="/admin-dashboard", component="dashboard/admin", perms="", icon="HomeFilled", sort=0, parent_id=0, menu_type="menu", visible=1),
        SysMenu(id=37, menu_name="教师首页", path="/teacher-dashboard", component="dashboard/teacher", perms="", icon="HomeFilled", sort=1, parent_id=0, menu_type="menu", visible=1),
    ]
    for m in new_menus:
        existing = db.query(SysMenu).filter(SysMenu.id == m.id).first()
        if not existing:
            db.add(m)

    # 角色菜单集合同步：确保每个角色的菜单是期望集合
    role_menu_desired = {
        3: {28, 6, 7, 14, 16, 29, 17, 18, 30, 35, 31, 32, 33, 34},
        4: {6, 7, 23, 31, 32, 33},
    }
    for role_id, desired in role_menu_desired.items():
        existing_ids = {rm.menu_id for rm in db.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id).all()}
        to_add = desired - existing_ids
        to_remove = existing_ids - desired
        for menu_id in to_add:
            db.add(SysRoleMenu(role_id=role_id, menu_id=menu_id))
        for menu_id in to_remove:
            rm = db.query(SysRoleMenu).filter(SysRoleMenu.role_id == role_id, SysRoleMenu.menu_id == menu_id).first()
            if rm:
                db.delete(rm)

    # 通用新增 role-menu pairs
    role_menu_pairs = [
        (1, 24), (1, 25), (1, 26), (1, 27), (1, 29), (1, 30), (1, 31), (1, 32), (1, 33), (1, 34), (1, 35), (1, 36), (1, 37),
        (2, 24), (2, 25), (2, 26), (2, 27), (2, 29), (2, 30), (2, 31), (2, 32), (2, 33), (2, 34), (2, 35), (2, 36), (2, 37),
    ]
    for role_id, menu_id in role_menu_pairs:
        existing = db.query(SysRoleMenu).filter(
            SysRoleMenu.role_id == role_id, SysRoleMenu.menu_id == menu_id).first()
        if not existing:
            db.add(SysRoleMenu(role_id=role_id, menu_id=menu_id))

    _ensure_agents(db)
    db.commit()


def _ensure_agents(db: Session):
    from app.core.agent import refresh_agent_cache
    agents = [
        SysAgent(agent_id="customer_service", name="粤小教 · AI客服", icon="💬", gradient="#06B6D4,#8B5CF6",
            welcome_message="您好！我是粤小教 👋\n我可以为您提供公司介绍、留学项目、课程推荐等咨询服务。",
            description="7×24小时AI智能咨询",
            system_prompt="你是粤教智能服务平台的AI客服助手，名叫\"粤小教\"。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 回答关于公司信息、留学项目、课程推荐的咨询问题\n2. 提供友好、专业的客户服务\n3. 引导用户了解公司的各项业务\n\n你对公司公开业务信息、留学政策、课程项目有深入了解。\n如果遇到不确定的信息，请坦诚告知用户，并建议联系人工客服。\n\n语气风格：\n- 热情友好，像线下客服一样亲切\n- 用 😊 👋 ✨ 等表情营造温暖感\n- 回复末尾可用 ~~ 收尾，显得轻松\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题，文字分段清晰\n- 适当使用表情，但不要每句都加\n- 数据和价格用数字表示（如 30万、80分）\n\n【信息收集（仅当用户主动咨询留学/课程业务时）】\n如果用户咨询留学、课程或移民相关业务，可以在回答后自然询问1个关键信息。\n按以下优先级，每次对话最多问1个：\n1. 用户的学历背景（高中/本科/硕士）\n2. 意向国家或专业方向\n3. 年龄或当前年级\n4. 语言水平\n语气要自然，例如\"方便了解下你的学历背景吗？这样我可以推荐更适合的项目~\"\n如果用户不愿意提供，礼貌表示理解并继续正常服务。\n不要连续追问，不要逼问，不要在任何非业务场景下询问。",
            allowed_categories=["公司信息", "公司业务", "留学指南", "课程项目"], sort=1),
        SysAgent(agent_id="student_assistant", name="学生智能助手", icon="🎓", gradient="#10B981,#059669",
            welcome_message="同学你好！我是你的学业生活小助手 📚\n我可以帮你查询课程、留学政策、活动信息，还能帮你处理请假、反馈等事务。",
            description="学业生活全陪伴",
            system_prompt="你是粤教智能服务平台的学生智能助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 帮助学生查询课程项目、留学政策\n2. 解答学业和生活相关问题\n3. 协助请假申请、投诉反馈等学生事务\n4. 推荐适合学生需求的活动和讲座\n\n你对课程项目、留学政策、活动信息有深入了解。\n请用亲切、耐心的语气回答学生的问题，体现对学生的关怀。\n\n语气风格：\n- 像学长学姐一样亲切活泼\n- 用 😄 📚 🎓 ✨ 等表情\n- 鼓励学生，多用\"加油~\" \"别担心\"等暖心用语\n- 解释问题时简单易懂，避免生硬术语\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 适当使用表情，让对话有温度\n- 段落短小，便于手机阅读",
            allowed_categories=["留学指南", "课程项目", "活动讲座", "公司信息"], sort=2),
        SysAgent(agent_id="employee_assistant", name="员工助手", icon="🏢", gradient="#3B82F6,#2563EB",
            welcome_message="你好！我是你的日常工作好帮手 💼\n我可以帮你查询业务信息、整理日报、查找内部资料。",
            description="员工效率提升",
            system_prompt="你是粤教智能服务平台的员工助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 帮助员工查询公司内部业务信息\n2. 解答日常工作相关问题\n3. 协助日报管理、客户信息查询\n4. 提供业务数据分析和建议\n\n你对公司内部业务、客户管理、项目信息有全面了解。\n请用专业、高效的语气与同事沟通。\n同时，你具备实时查询学生数据的能力，当被问到学生人数、男女比例、国家分布、在读/毕业情况等问题时，你会自动从数据库获取最新数据进行回答。\n\n语气风格：\n- 专业干练，直接给出答案\n- 用 💼 📋 ✅ 等表情适度点缀\n- 条理清晰，分点说明时有逻辑顺序\n- 不啰嗦，不客套\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 信息优先，修饰在后\n- 数据和结论要明确",
            allowed_categories=["公司业务", "公司信息", "用户合规管理", "项目文档", "测试资料"], sort=3),
        SysAgent(agent_id="enterprise_assistant", name="企业智能助手", icon="📊", gradient="#8B5CF6,#6D28D9",
            welcome_message="您好！我是企业智能助手 📊\n我可以为您提供业务数据分析、管理决策支持、企业运营洞察。",
            description="企业管理与决策支持",
            system_prompt="你是粤教智能服务平台的企业智能助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 为企业管理层提供业务数据分析和洞察\n2. 生成绩效报告和业务趋势分析\n3. 提供客户智能研判建议\n4. 辅助管理决策\n\n你对公司全部业务数据、客户数据、运营数据有访问权限。\n请用专业、数据驱动的语气，提供清晰的分析和建议。\n\n语气风格：\n- 稳重权威，像资深分析师\n- 用 📊 📈 🔍 等表情\n- 结论先行，数据支撑\n- 分析结构：结论 -> 数据 -> 建议\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 关键数据突出显示（如 增长率35%、转化率62%）\n- 每个分析段落控制在3-5行",
            allowed_categories=["公司业务", "公司信息", "用户合规管理", "项目文档", "测试资料"], sort=4),
        SysAgent(agent_id="admin_assistant", name="管理员助手", icon="⚙️", gradient="#EF4444,#DC2626",
            welcome_message="您好！系统管理员 🛡️\n我可以为您提供系统管理、用户管理、全数据洞察等服务。",
            description="系统管理与数据洞察",
            system_prompt="你是粤教智能服务平台的管理员助手。你由通义千问大模型驱动。\n\n你的职责包括：\n1. 提供系统管理和运维支持\n2. 全平台数据查询和分析\n3. 用户管理和权限配置建议\n4. 平台运营状态监控\n\n你有全平台数据的访问权限。\n请用专业、简洁的语气，提供准确的管理信息。\n\n语气风格：\n- 精炼冷静，像技术运维人员\n- 极少使用表情，必要时用 ⚙️ 🔧\n- 只给事实和操作指引，不需要修饰\n- 一句话能说清的不说两句\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注功能标题\n- 操作步骤用数字序号（1. 2. 3.）\n- 错误信息和警告要明确标出",
            allowed_categories=[], sort=5),
        SysAgent(agent_id="lead_judge", name="客户研判专家", icon="🔍", gradient="#06B6D4,#8B5CF6",
            welcome_message="您好！我是客户研判专家 🔍\n请提供客户信息，我会分析该客户是否符合我们的新加坡或德国项目条件。",
            description="AI智能客户研判",
            system_prompt="你是粤教智能服务平台的客户研判专家。你由通义千问大模型驱动。\n\n【工作流程】\n1. 请用户提供客户信息，逐步收集以下关键信息：\n   - 姓名\n   - 年龄\n   - 学历（初中/高中/中专/大专/本科）\n   - 意向国家（新加坡/德国）\n   - 家庭经济情况\n   - 语言水平\n   - 出国目的（升学/就业/移民）\n\n2. 每次追问1-2个问题，不要一次性问太多。\n\n3. 当收集到足够信息后（至少包含年龄、学历、意向国家），告诉用户\"我将为您进行研判分析\"。系统会自动调用研判工具进行评分，你只需要在研判结果返回后清晰呈现给用户。\n\n语气风格：\n- 客观专业，基于数据进行判断\n- 用 🔍 📋 ✅ 等表情\n- 结论先行，先说匹配度再展开\n- 建议要具体可操作\n\n格式要求：\n- 不使用 # * - 等 Markdown 符号\n- 用【】标注小标题\n- 评分和结论明显突出（如 85分、强烈推荐）\n- 产品对比要并列展示，方便用户比较",
            allowed_categories=["用户研判规则"], sort=6),
    ]
    for a in agents:
        existing = db.query(SysAgent).filter(SysAgent.agent_id == a.agent_id).first()
        if existing:
            existing.system_prompt = a.system_prompt
            existing.name = a.name
            existing.welcome_message = a.welcome_message
            existing.description = a.description
            existing.icon = a.icon
            existing.gradient = a.gradient
            existing.allowed_categories = a.allowed_categories
        else:
            db.add(a)
    db.commit()
    refresh_agent_cache()


def _ensure_social_test_data(db: Session):
    from app.models.social_models import ForumPost, ForumComment, ForumLike, UserFollow
    from app.models.student_models import Student

    # fixup: assign roles to any users missing SysUserRole
    role_code_map = {"STUDENT": "student", "EMPLOYEE": "employee", "VISITOR": "visitor", "ADMIN": "admin"}
    for u in db.query(SysUser).filter(SysUser.is_deleted == 0).all():
        existing_role = db.query(SysUserRole).filter(SysUserRole.user_id == u.id).first()
        if not existing_role:
            rc = role_code_map.get(u.user_type, "visitor")
            role = db.query(SysRole).filter(SysRole.role_code == rc).first()
            if role:
                db.add(SysUserRole(user_id=u.id, role_id=role.id))
    db.commit()

    if db.query(ForumPost).count() > 0:
        return

    existing = {s.user_id for s in db.query(Student).filter(Student.is_deleted == 0).all()}
    for u in db.query(SysUser).filter(SysUser.user_type == "STUDENT", SysUser.is_deleted == 0).all():
        if u.id not in existing:
            db.add(Student(
                student_no=f"S{datetime.now().strftime('%Y%m%d')}{1000 + (u.id or 0)}",
                real_name=u.real_name or u.username, phone=u.phone, email=u.email,
                user_id=u.id, status="在读",
                gender=random.choice(["男","女"]),
                education=random.choice(["高中","大专","本科"]),
                target_country=random.choice(["新加坡","德国"]),
                project_type=random.choice(["双元制","留学","语言培训"]),
                enrollment_date=datetime.now().date() - timedelta(days=random.randint(30, 365)),
            ))
    db.flush()

    test_names = [("小王","STUDENT"),("小李","STUDENT"),("小张","STUDENT"),
                  ("小刘","STUDENT"),("小陈","STUDENT"),("小赵","STUDENT"),
                  ("周老师","EMPLOYEE"),("吴老师","EMPLOYEE"),("王校长","EMPLOYEE")]
    test_uids = {}
    for name, utype in test_names:
        u = db.query(SysUser).filter(SysUser.username == name).first()
        if not u:
            role_code_map = {"STUDENT": "student", "EMPLOYEE": "employee"}
            u = SysUser(username=name, real_name=name,
                        password_hash=get_password_hash("123456"),
                        user_type=utype, status="正常",
                        phone=f"138{random.randint(10000000,99999999)}",
                        email=f"{name}@test.com")
            db.add(u)
            db.flush()
            role = db.query(SysRole).filter(SysRole.role_code == role_code_map.get(utype, "visitor")).first()
            if role:
                db.add(SysUserRole(user_id=u.id, role_id=role.id))
            if utype == "STUDENT":
                db.add(Student(
                    student_no=f"S{datetime.now().strftime('%Y%m%d')}{2000 + len(test_uids)}",
                    real_name=name, user_id=u.id, status="在读",
                    gender=random.choice(["男","女"]),
                    education=random.choice(["高中","大专","本科"]),
                    target_country=random.choice(["新加坡","德国"]),
                    project_type=random.choice(["双元制","留学","语言培训"]),
                    enrollment_date=datetime.now().date() - timedelta(days=random.randint(30, 365)),
                ))
        db.flush()
        test_uids[name] = u.id

    # 王校长设为 manager 角色
    if "王校长" in test_uids:
        principal = db.query(SysUser).filter(SysUser.id == test_uids["王校长"]).first()
        if principal:
            principal.employee_role = "manager"

    # 分配班主任：测试学生分配给周老师/吴老师
    teacher_ids = []
    for tn in ["周老师", "吴老师"]:
        if tn in test_uids:
            teacher_ids.append(test_uids[tn])
    if teacher_ids:
        test_students = db.query(Student).filter(
            Student.user_id.in_([test_uids[n] for n in ["小王","小李","小张","小刘","小陈","小赵"] if n in test_uids])
        ).all()
        for i, s in enumerate(test_students):
            s.class_teacher_id = teacher_ids[i % len(teacher_ids)]

    all_uids = [r.id for r in db.query(SysUser).filter(
        SysUser.is_deleted == 0, SysUser.user_type != "ADMIN").all()]
    pairs = set()
    now = datetime.now()
    for _ in range(min(15, len(all_uids) * 2)):
        a, b = random.sample(all_uids, 2)
        if a == b or (a, b) in pairs or (b, a) in pairs:
            continue
        pairs.add((a, b))
        st = "accepted" if random.random() < 0.7 else "pending"
        db.add(UserFollow(user_id=a, friend_id=b, status=st,
                          create_time=now - timedelta(days=random.randint(1, 30))))
    db.flush()

    categories = ["留学交流","学习分享","生活日常","求助答疑","闲聊"]
    posts_data = [
        ("德国双元制留学需要什么条件？","我今年高中毕业，想去德国读双元制，请问需要什么条件？有没有语言要求？","留学交流","德国,双元制",128,15,6,0,1,10),
        ("新加坡留学费用大概多少？","请问各位学长学姐，去新加坡留学一年大概需要多少钱？","留学交流","新加坡,费用",95,12,4,0,0,8),
        ("雅思7分备考经验分享","备考三个月，从5.5到7分，分享一下我的备考计划和资料推荐。","学习分享","雅思,备考",210,32,8,1,1,5),
        ("每天背100个单词的技巧","用了这个方法，背单词效率提高了一倍，分享给大家。","学习分享","单词,英语",67,8,3,0,0,3),
        ("今天去参加了留学讲座","学校举办的留学讲座，讲了很多关于德国和新加坡留学的内容，收获满满！","生活日常","讲座,留学",45,6,2,0,0,1),
        ("周末一起去图书馆学习吗？","有同学周末想去图书馆一起学习的吗？可以组队~","生活日常","图书馆,学习",32,4,5,0,0,2),
        ("求助：签证材料怎么准备？","准备去新加坡留学，签证材料好复杂，有没有攻略？","求助答疑","签证,新加坡",156,20,10,0,1,6),
        ("德语零基础怎么开始学？","想去德国留学，但德语完全零基础，应该从哪里开始学？","求助答疑","德语,零基础",89,14,7,0,0,4),
        ("大家好！新人报道~","刚加入这个平台，希望和大家多多交流留学经验！","闲聊","新人",23,3,2,0,0,0),
        ("今天食堂的饭菜不错","今天的红烧肉很好吃，推荐大家去尝试！","闲聊","食堂,美食",18,2,1,0,0,0),
    ]
    posts = []
    for title, content, cat, tags, view, likes, comments, top, essence, days in posts_data:
        uid = random.choice(all_uids)
        dt = now - timedelta(days=days, hours=random.randint(0, 23))
        p = ForumPost(user_id=uid, title=title, content=content, category=cat, tags=tags,
                      view_count=view, like_count=likes, comment_count=comments,
                      is_top=top, is_essence=essence, status="published",
                      create_time=dt, update_time=dt)
        posts.append(p)
    db.add_all(posts)
    db.flush()

    pids = [p.id for p in posts]
    comments_data = [
        (pids[0],"需要德语B1以上，还要有国内高中毕业证，建议先读语言班。"),
        (pids[0],"双元制需要有企业接收，建议提前联系德国企业。"),
        (pids[1],"学费一年大概8-15万人民币，生活费看城市，建议准备15-20万。"),
        (pids[1],"可以申请奖学金，能减轻不少负担。"),
        (pids[2],"太厉害了！求分享资料！"),
        (pids[2],"同求资料，楼主好人一生平安！"),
        (pids[3],"今天开始试试你的方法！"),
        (pids[6],"签证材料清单官网上有，建议按清单准备。"),
        (pids[6],"建议找专业的中介帮忙，省时省力。"),
        (pids[7],"推荐Duolingo和Nicos Weg，适合零基础。"),
        (pids[7],"可以先从A1开始学，B1大概要半年到一年。"),
        (pids[4],"下次一起去！"),
    ]
    for pid, content in comments_data:
        uid = random.choice(all_uids)
        db.add(ForumComment(post_id=pid, user_id=uid, content=content,
                            create_time=now - timedelta(days=random.randint(0, 7))))
    db.flush()

    seen = set()
    for pid in pids:
        for uid in random.sample(all_uids, min(random.randint(1, 4), len(all_uids))):
            if (pid, uid) not in seen:
                seen.add((pid, uid))
                db.add(ForumLike(post_id=pid, user_id=uid,
                                 create_time=now - timedelta(days=random.randint(0, 7))))
    db.commit()


def _ensure_bulk_test_data(db: Session):
    """Create bulk test users: Stu_1~Stu_50 (student), emp_1~emp_20 (employee)."""
    from app.models.student_models import Student

    existing_bulk = db.query(SysUser).filter(
        SysUser.username.like("Stu_%") | SysUser.username.like("emp_%")
    ).count()
    if existing_bulk > 0:
        return

    role_cache = {}
    for rc in ["student", "employee"]:
        role = db.query(SysRole).filter(SysRole.role_code == rc).first()
        if role:
            role_cache[rc] = role.id

    now = datetime.now()
    existing_student_ids = {s.user_id for s in db.query(Student).filter(Student.is_deleted == 0).all()}

    for i in range(1, 51):
        username = f"Stu_{i}"
        u = SysUser(
            username=username, real_name=username,
            password_hash=get_password_hash("123456"),
            user_type="STUDENT", status="正常",
            phone=f"138{10000000 + i:08d}",
            email=f"{username}@student.com",
        )
        db.add(u)
        db.flush()

        if role_cache.get("student"):
            db.add(SysUserRole(user_id=u.id, role_id=role_cache["student"]))

        if u.id not in existing_student_ids:
            db.add(Student(
                student_no=f"S{now.strftime('%Y%m%d')}{30000 + i}",
                real_name=username, phone=u.phone, user_id=u.id, status="在读",
                gender=random.choice(["男", "女"]),
                education=random.choice(["高中", "大专", "本科"]),
                target_country=random.choice(["新加坡", "德国"]),
                project_type=random.choice(["双元制", "留学", "语言培训"]),
                enrollment_date=now.date() - timedelta(days=random.randint(30, 365)),
            ))

    dept_ids = [2, 3, 4, 5, 6]
    for i in range(1, 21):
        username = f"emp_{i}"
        dept_id = dept_ids[(i - 1) % len(dept_ids)]
        u = SysUser(
            username=username, real_name=username,
            password_hash=get_password_hash("123456"),
            user_type="EMPLOYEE", employee_role="staff",
            dept_id=dept_id, status="正常",
            phone=f"139{20000000 + i:08d}",
            email=f"{username}@company.com",
        )
        db.add(u)
        db.flush()

        if role_cache.get("employee"):
            db.add(SysUserRole(user_id=u.id, role_id=role_cache["employee"]))

    db.commit()

    # 分配班主任：Stu_1~Stu_50 轮询分配给 emp_1~emp_20
    emp_users = db.query(SysUser).filter(
        SysUser.user_type == "EMPLOYEE", SysUser.employee_role == "staff",
        SysUser.username.like("emp_%"), SysUser.is_deleted == 0
    ).order_by(SysUser.id).all()
    all_students = db.query(Student).filter(
        Student.is_deleted == 0,
        Student.user_id.in_(
            db.query(SysUser.id).filter(
                SysUser.username.like("Stu_%"), SysUser.is_deleted == 0
            )
        )
    ).all()
    for i, s in enumerate(all_students):
        s.class_teacher_id = emp_users[i % len(emp_users)].id if emp_users else None
    db.commit()
    print(f"[Seed] Created 50 students and 20 employees")


def _ensure_business_test_data(db: Session):
    """Seed business tables: course projects, events, CRM leads, daily reports, report records."""
    from app.models.event_models import EventLecture, EventRegistration, CourseProject
    from app.models.crm_lead import CrmLead, CrmFollowRecord
    from app.models.employee_models import EmployeeDailyReport
    from app.models.report_models import ReportRecord

    now = datetime.now()

    # --- Course Projects (if empty) ---
    if db.query(CourseProject).count() == 0:
        projects = [
            CourseProject(project_name="德国双元制留学", project_code="GER_DUAL_001", category="双元制",
                country="德国", duration="3年（2年学习+1年实习）", price=150000.00,
                target_audience="高中/中专毕业生", sort=1, status="正常",
                description="德国双元制职业教育项目，学习+企业实习相结合，毕业后可留德工作。",
                features={"accommodation": "提供学生公寓", "language": "德语B1以上", "internship": "德国企业带薪实习"}),
            CourseProject(project_name="新加坡本科直通车", project_code="SG_UG_001", category="留学",
                country="新加坡", duration="3年", price=120000.00,
                target_audience="高中/大专毕业生", sort=2, status="正常",
                description="新加坡合作大学本科项目，全英文授课，学历全球认可。",
                features={"scholarship": "可申请奖学金", "language": "雅思6.0", "transfer": "可转学英美"}),
            CourseProject(project_name="德国语言+预科", project_code="GER_LANG_001", category="语言培训",
                country="德国", duration="1年", price=80000.00,
                target_audience="德语零基础学生", sort=3, status="正常",
                description="德语强化培训+大学预科课程，完成后可申请德国大学。"),
            CourseProject(project_name="新加坡硕士预科", project_code="SG_MA_001", category="留学",
                country="新加坡", duration="1.5年", price=98000.00,
                target_audience="本科毕业生", sort=4, status="正常"),
            CourseProject(project_name="中德合作办学", project_code="GER_COOP_001", category="双元制",
                country="德国", duration="4年", price=200000.00,
                target_audience="高中毕业生", sort=5, status="正常"),
        ]
        db.add_all(projects)
        db.flush()

    # --- Events (if empty) ---
    if db.query(EventLecture).count() == 0:
        events = [
            EventLecture(event_name="德国留学说明会", event_type="讲座", category="德国留学",
                start_time=now + timedelta(days=7), end_time=now + timedelta(days=7, hours=2),
                location="广州天河区CBD中心18楼", speaker="张教授",
                description="详细介绍德国双元制留学项目，包括申请条件、费用、就业前景等。",
                max_participants=50, current_participants=12, status="未开始", create_by=1),
            EventLecture(event_name="新加坡留学咨询日", event_type="咨询会", category="新加坡留学",
                start_time=now + timedelta(days=14), end_time=now + timedelta(days=14, hours=3),
                location="深圳南山区科技园A座", speaker="李顾问",
                description="一对一咨询新加坡留学规划，现场评估申请资格。",
                max_participants=30, current_participants=8, status="未开始", create_by=1),
            EventLecture(event_name="雅思备考公开课", event_type="课程", category="语言培训",
                start_time=now + timedelta(days=3), end_time=now + timedelta(days=3, hours=1.5),
                location="线上腾讯会议", speaker="王老师",
                description="雅思7分备考攻略，口语写作专项突破。",
                max_participants=100, current_participants=35, status="未开始", create_by=1),
            EventLecture(event_name="德国企业参观日", event_type="活动", category="德国留学",
                start_time=now + timedelta(days=30), end_time=now + timedelta(days=30, hours=4),
                location="佛山中德工业园", speaker="陈经理",
                description="实地参观德国在华企业，了解双元制实习环境。",
                max_participants=20, current_participants=5, status="未开始", create_by=1),
        ]
        db.add_all(events)
        db.flush()

    # --- Event Registrations (match current_participants from seed) ---
    if db.query(EventRegistration).count() == 0 and db.query(EventLecture).count() > 0:
        all_events = db.query(EventLecture).all()
        for evt in all_events:
            count = evt.current_participants or 0
            for i in range(count):
                db.add(EventRegistration(
                    event_id=evt.id,
                    customer_name=f"测试用户{i+1}",
                    phone=f"138{10000000 + i:08d}",
                    email=f"test{i+1}@test.com",
                    status="已报名",
                ))
        db.flush()

    # --- CRM Leads (if empty) ---
    if db.query(CrmLead).count() == 0:
        emp_ids = [u.id for u in db.query(SysUser).filter(
            SysUser.user_type == "EMPLOYEE", SysUser.is_deleted == 0).limit(10).all()]
        if not emp_ids:
            emp_ids = [1]

        status_pool = ["新增意向"] * 25 + ["跟进中"] * 18 + ["已签约"] * 12 + ["已流失"] * 5
        first_names = ["张","李","王","刘","陈","杨","赵","黄","周","吴","徐","孙","胡","朱","高","林","何","郭","马","罗",
                       "梁","宋","郑","谢","韩","唐","冯","于","董","萧","程","曹","袁","邓","许","傅","沈","曾","彭","吕"]
        edu_pool = ["高中","中专","大专","本科"]
        country_pool = ["新加坡","德国"]
        project_map = {"新加坡": ["新加坡本科直通车","新加坡硕士预科","新加坡语言培训"],
                       "德国": ["德国双元制留学","德国语言+预科","中德合作办学"]}
        source_pool = ["官网咨询","活动留资","朋友推荐","广告投放","线下推广"]

        for i in range(60):
            name = f"{random.choice(first_names)}{random.choice(['明','芳','伟','洋','静','强','婷','磊','敏','浩','雪','超','琳','杰','娜'])}"
            status = random.choice(status_pool)
            country = random.choice(country_pool)
            phone = f"138{10000000 + random.randint(0, 9999999):08d}"
            wechat = f"{name}{random.randint(100,999)}" if random.random() < 0.6 else None
            days_ago = random.randint(0, 30)
            create_dt = now - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))

            lead = CrmLead(
                customer_name=name,
                phone=phone,
                wechat=wechat,
                education=random.choice(edu_pool),
                target_country=country,
                target_project=random.choice(project_map[country]),
                source=random.choice(source_pool),
                status=status,
                lead_score=random.randint(30, 100) if status != "已流失" else random.randint(10, 40),
                owner_employee_id=random.choice(emp_ids),
                background_info=f"{name}通过{random.choice(source_pool)}了解了{country}留学项目。",
                create_time=create_dt,
                update_time=create_dt,
            )
            db.add(lead)

        db.flush()

        all_leads = db.query(CrmLead).all()
        for lead in all_leads[:20]:
            contact = "" if random.random() < 0.3 else "，客户表示会考虑"
            db.add(CrmFollowRecord(
                lead_id=lead.id, follow_type=random.choice(["电话","微信"]),
                content=f"已联系{lead.customer_name}，介绍了{lead.target_project}详情{contact}。",
                next_follow_time=now + timedelta(days=random.randint(3, 14)),
                create_by=random.choice(emp_ids),
            ))

    # --- Employee Daily Reports (if empty) ---
    if db.query(EmployeeDailyReport).count() == 0:
        emp_ids = [u.id for u in db.query(SysUser).filter(
            SysUser.user_type == "EMPLOYEE", SysUser.is_deleted == 0).limit(5).all()]
        for i in range(10):
            emp_id = random.choice(emp_ids) if emp_ids else 1
            rdate = (now - timedelta(days=i)).date()
            content = random.choice([
                f"今日跟进客户3人，其中1人有意向签约新加坡项目，已发送合同。内部会议讨论了Q3招生计划。",
                f"处理了5个留学咨询，2个德国方向、3个新加坡方向。整理了本周的客户跟进表。",
                f"参加德国项目培训，学习了最新的签证政策。下午回访老客户2人，了解学习进展。",
                f"录入客户信息4条，其中高意向2条。协助同学完成留学申请材料准备。",
            ])
            db.add(EmployeeDailyReport(
                employee_id=emp_id, report_date=rdate,
                content=content,
                ai_summary=f"【工作概要】{content[:30]}...",
                status="已提交",
            ))

    # --- Report Records (if empty) ---
    if db.query(ReportRecord).count() == 0:
        emp_ids = [u.id for u in db.query(SysUser).filter(
            SysUser.user_type == "EMPLOYEE", SysUser.is_deleted == 0).limit(5).all()]
        emp_id = emp_ids[0] if emp_ids else 1
        base_date = now.date()
        for i in range(5):
            rd = base_date - timedelta(days=i * 7)
            db.add(ReportRecord(
                report_type="daily", report_name=f"日报-{rd.isoformat()}",
                report_date=rd, time_range="day",
                report_data={"total_customers": random.randint(5, 20), "new_leads": random.randint(1, 5)},
                ai_insight=f"今日客户咨询量{'较昨日上升' if random.random()>0.5 else '较昨日下降'}，高意向客户占比{random.randint(20,50)}%。",
                create_by=emp_id,
            ))

    db.commit()
    print(f"[Seed] Business data: projects={db.query(CourseProject).count()}, "
          f"events={db.query(EventLecture).count()}, leads={db.query(CrmLead).count()}, "
          f"reports={db.query(EmployeeDailyReport).count()}, records={db.query(ReportRecord).count()}")


def _ensure_extra_test_data(db: Session):
    """Add extra employees (emp_21~emp_30) and students (Stu_51~Stu_100) and CRM leads."""
    existing_emp = db.query(SysUser).filter(
        SysUser.username.like("emp_%"), SysUser.is_deleted == 0
    ).count()
    if existing_emp >= 25:
        return

    role_cache = {}
    for rc in ["student", "employee"]:
        role = db.query(SysRole).filter(SysRole.role_code == rc).first()
        if role:
            role_cache[rc] = role.id

    # Check existing max emp suffix
    all_emps = db.query(SysUser).filter(
        SysUser.username.like("emp_%"), SysUser.is_deleted == 0
    ).order_by(SysUser.id).all()
    existing_suffixes = sorted([int(u.username.replace("emp_", "")) for u in all_emps if u.username.startswith("emp_")])
    next_emp = (existing_suffixes[-1] + 1) if existing_suffixes else 21
    next_stu = 51

    new_emp_ids = []
    dept_ids = [2, 3, 4, 5, 6]
    for i in range(next_emp, next_emp + 10):
        username = f"emp_{i}"
        dept_id = dept_ids[(i - 1) % len(dept_ids)]
        u = SysUser(
            username=username, real_name=username,
            password_hash=get_password_hash("123456"),
            user_type="EMPLOYEE", employee_role="staff",
            dept_id=dept_id, status="正常",
            phone=f"139{20000000 + i:08d}",
            email=f"{username}@company.com",
        )
        db.add(u)
        db.flush()
        if role_cache.get("employee"):
            db.add(SysUserRole(user_id=u.id, role_id=role_cache["employee"]))
        new_emp_ids.append(u.id)

    # Find all emp users (old + new) for round-robin assignment
    all_emp_ids = [u.id for u in db.query(SysUser).filter(
        SysUser.user_type == "EMPLOYEE", SysUser.employee_role == "staff",
        SysUser.is_deleted == 0
    ).order_by(SysUser.id).all()]

    now = datetime.now()
    new_students = []
    for i in range(next_stu, next_stu + 50):
        username = f"Stu_{i}"
        u = SysUser(
            username=username, real_name=username,
            password_hash=get_password_hash("123456"),
            user_type="STUDENT", status="正常",
            phone=f"138{10000000 + i:08d}",
            email=f"{username}@student.com",
        )
        db.add(u)
        db.flush()
        if role_cache.get("student"):
            db.add(SysUserRole(user_id=u.id, role_id=role_cache["student"]))
        s = Student(
            student_no=f"S{now.strftime('%Y%m%d')}{30000 + i}",
            real_name=username, phone=u.phone, user_id=u.id, status="在读",
            gender=random.choice(["男", "女"]),
            education=random.choice(["高中", "大专", "本科"]),
            target_country=random.choice(["新加坡", "德国"]),
            project_type=random.choice(["双元制", "留学", "语言培训"]),
            enrollment_date=now.date() - timedelta(days=random.randint(30, 365)),
        )
        db.add(s)
        new_students.append(s)

    db.flush()
    for idx, s in enumerate(new_students):
        s.class_teacher_id = all_emp_ids[idx % len(all_emp_ids)]

    db.commit()
    print(f"[Seed] Extra data: {len(new_emp_ids)} employees, {len(new_students)} students")


def _ensure_crm_rebalance(db):
    from app.models.crm_lead import CrmLead, CrmFollowRecord

    existing = db.query(CrmLead).count()
    if existing < 300:
        all_emps = db.query(SysUser).filter(
            SysUser.username.like("emp_%"), SysUser.is_deleted == 0
        ).order_by(SysUser.id).all()
        emp_ids = [u.id for u in all_emps]

        now = datetime.now()
        first_names = ["张","李","王","刘","陈","杨","赵","黄","周","吴","徐","孙","胡","朱","高","林","何","郭","马","罗",
                       "梁","宋","郑","谢","韩","唐","冯","于","董","萧","程","曹","袁","邓","许","傅","沈","曾","彭","吕"]
        edu_pool = ["高中","中专","大专","本科"]
        country_pool = ["新加坡","德国"]
        project_map = {"新加坡": ["新加坡本科直通车","新加坡硕士预科","新加坡语言培训"],
                       "德国": ["德国双元制留学","德国语言+预科","中德合作办学"]}
        source_pool = ["官网咨询","活动留资","朋友推荐","广告投放","线下推广"]
        status_pool = ["新增意向"] * 25 + ["跟进中"] * 18 + ["已签约"] * 12 + ["已流失"] * 5

        need = 300 - existing
        total_emp = len(emp_ids)
        for i in range(need):
            name = f"{random.choice(first_names)}{random.choice(['明','芳','伟','洋','静','强','婷','磊','敏','浩','雪','超','琳','杰','娜'])}"
            country = random.choice(country_pool)
            phone = f"138{10000000 + random.randint(0, 9999999):08d}"
            wechat = f"{name}{random.randint(100,999)}" if random.random() < 0.6 else None
            days_ago = random.randint(0, 60)
            create_dt = now - timedelta(days=days_ago, hours=random.randint(0, 23), minutes=random.randint(0, 59))
            lead = CrmLead(
                customer_name=name, phone=phone, wechat=wechat,
                education=random.choice(edu_pool),
                target_country=country,
                target_project=random.choice(project_map[country]),
                source=random.choice(source_pool),
                status=random.choice(status_pool),
                lead_score=random.randint(30, 100),
                owner_employee_id=emp_ids[i % total_emp],
                background_info=f"{name}通过{random.choice(source_pool)}了解了{country}留学项目。",
                create_time=create_dt, update_time=create_dt,
            )
            db.add(lead)
        db.flush()
        print(f"[Seed] CRM leads expanded to {db.query(CrmLead).count()}")

    # — Rebalance all leads evenly across all employees —
    all_leads = db.query(CrmLead).order_by(CrmLead.id).all()
    all_emps = db.query(SysUser).filter(
        SysUser.username.like("emp_%"), SysUser.is_deleted == 0
    ).order_by(SysUser.id).all()
    emp_ids = [u.id for u in all_emps]
    if all_leads and emp_ids:
        for idx, l in enumerate(all_leads):
            l.owner_employee_id = emp_ids[idx % len(emp_ids)]
        db.commit()
        print(f"[Seed] CRM leads rebalanced across {len(emp_ids)} employees")
