import re
import json
from typing import Any, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from langchain_core.messages import SystemMessage, HumanMessage

from app.core.llm import get_llm

# ── Schema definitions ──────────────────────────────────────────────

CRM_SCHEMA_DESCRIPTION = """
表名: crm_lead (意向客户表)
字段: id(BIGINT), customer_name(VARCHAR), phone(VARCHAR), email(VARCHAR), wechat(VARCHAR), gender(VARCHAR), age(INT), education(VARCHAR), target_country(VARCHAR), target_project(VARCHAR), budget_range(VARCHAR), background_info(TEXT), source(VARCHAR), status(VARCHAR), lead_score(INT), owner_employee_id(BIGINT), next_follow_time(DATETIME), create_time(DATETIME), is_deleted(SMALLINT)

表名: crm_follow_record (跟进记录表)
字段: id(BIGINT), lead_id(BIGINT), follow_type(VARCHAR), content(TEXT), next_follow_time(DATETIME), create_by(BIGINT), create_time(DATETIME)

表名: crm_lead_tag (客户标签表)
字段: id(BIGINT), lead_id(BIGINT), tag_name(VARCHAR), create_time(DATETIME)
"""

STUDENT_SCHEMA_DESCRIPTION = """
表名: student (学生信息表)
字段: id(BIGINT), student_no(VARCHAR), real_name(VARCHAR), gender(VARCHAR), birth_date(DATE), phone(VARCHAR), email(VARCHAR), education(VARCHAR), target_country(VARCHAR), project_type(VARCHAR), enrollment_date(DATE), expected_graduation_date(DATE), class_teacher_id(BIGINT), status(VARCHAR), user_id(BIGINT), create_time(DATETIME), is_deleted(SMALLINT)

表名: student_score (学生成绩表)
字段: id(BIGINT), student_id(BIGINT), course_name(VARCHAR), score(DECIMAL), grade_level(VARCHAR), semester(VARCHAR), exam_type(VARCHAR), create_by(BIGINT), create_time(DATETIME)

表名: student_psych_profile (心理档案)
字段: id(BIGINT), student_id(BIGINT), latest_emotion_tag(VARCHAR), emotion_score(INT), risk_level(VARCHAR), update_time(DATETIME)

表名: student_feedback_ticket (投诉反馈)
字段: id(BIGINT), student_id(BIGINT), category(VARCHAR), priority(VARCHAR), title(VARCHAR), content(TEXT), status(VARCHAR), handler_id(BIGINT), create_time(DATETIME)
"""

ORG_SCHEMA_DESCRIPTION = """
表名: sys_user (系统用户表)
字段: id(BIGINT), username(VARCHAR), real_name(VARCHAR), user_type(VARCHAR: ADMIN/EMPLOYEE/STUDENT/VISITOR), employee_role(VARCHAR), dept_id(BIGINT), email(VARCHAR), phone(VARCHAR), status(VARCHAR), create_time(DATETIME), is_deleted(SMALLINT)

表名: sys_dept (部门表)
字段: id(BIGINT), dept_name(VARCHAR), dept_code(VARCHAR), parent_id(BIGINT), leader(VARCHAR), phone(VARCHAR), status(VARCHAR)

关联: sys_user.dept_id = sys_dept.id
"""

EVENT_SCHEMA_DESCRIPTION = """
表名: event_lecture (活动表)
字段: id(BIGINT), event_name(VARCHAR), event_type(VARCHAR), category(VARCHAR), start_time(DATETIME), end_time(DATETIME), location(VARCHAR), description(TEXT), speaker(VARCHAR), max_participants(INT), current_participants(INT), status(VARCHAR), create_time(DATETIME), is_deleted(SMALLINT)

表名: event_registration (报名表)
字段: id(BIGINT), event_id(BIGINT), customer_name(VARCHAR), phone(VARCHAR), email(VARCHAR), wechat(VARCHAR), status(VARCHAR), create_time(DATETIME)

表名: course_project (课程项目表)
字段: id(BIGINT), project_name(VARCHAR), project_code(VARCHAR), category(VARCHAR), country(VARCHAR), duration(VARCHAR), price(DECIMAL), target_audience(TEXT), description(TEXT), status(VARCHAR), sort(INT), is_deleted(SMALLINT)
"""

REPORT_SCHEMA_DESCRIPTION = """
表名: employee_daily_report (日报表)
字段: id(BIGINT), employee_id(BIGINT), report_date(DATE), content(TEXT), ai_summary(TEXT), work_categories(JSON), status(VARCHAR), create_time(DATETIME)

表名: report_record (报告记录表)
字段: id(BIGINT), report_type(VARCHAR), report_name(VARCHAR), report_date(DATE), time_range(VARCHAR), report_data(JSON), ai_insight(TEXT), create_by(BIGINT), create_time(DATETIME)
"""

ALL_SCHEMAS = {
    "crm": CRM_SCHEMA_DESCRIPTION,
    "student": STUDENT_SCHEMA_DESCRIPTION,
    "org": ORG_SCHEMA_DESCRIPTION,
    "event": EVENT_SCHEMA_DESCRIPTION,
    "report": REPORT_SCHEMA_DESCRIPTION,
}

# Agent → 可查的 schema 列表
AGENT_ALLOWED_SCHEMAS = {
    "employee_assistant":   ["crm", "student", "org", "event", "report"],
    "enterprise_assistant": ["crm", "student", "org", "event", "report"],
    "admin_assistant":      ["crm", "student", "org", "event", "report"],
    "student_assistant":    ["student", "event"],
    "customer_service":     [],
    "lead_judge":           [],
}

SYSTEM_PROMPT_TEMPLATE = """你是一个专业的SQL查询助手，负责将用户的中文自然语言查询转换为SQL查询语句。
{schema_desc}

规则:
1. 只生成 SELECT 查询语句，不允许生成 INSERT、UPDATE、DELETE、DROP、ALTER 等语句
2. 始终添加条件 WHERE is_deleted = 0 (如果表有该字段)
3. 查询范围仅限于上述表
4. 使用中文别名(AS)使结果易于理解
5. 使用 COUNT(*) 进行计数统计，使用 GROUP BY 进行分组统计
6. 时间字段使用 DATE() 或 DATE_FORMAT() 进行格式化比较
7. 返回格式: 请用以下JSON格式返回:
{{
    "sql": "生成的SQL语句",
    "explanation": "对查询的简要中文解释，说明查什么、怎么查"
}}

只返回上述JSON，不要返回其他内容。
"""

INTENT_PROMPT = """判断用户的问题是否在询问数据库数据（查询、统计、搜索等），返回JSON：
{{
    "is_query": true/false,
    "target_tables": ["crm", "student", "org", "event", "report"],
    "reason": "判断理由"
}}

目标表可选值说明：
- crm: 客户/意向/跟进/线索
- student: 学生/学员/成绩/心理/反馈
- org: 组织/用户/部门/员工
- event: 活动/讲座/报名/课程项目
- report: 日报/报告/统计

用户问题: {query}

只返回JSON，不要其他内容。
"""

# ── Helpers ──────────────────────────────────────────────────────────

def _validate_sql(sql: str) -> str:
    sql = sql.strip().strip(";")
    sql_upper = sql.upper().strip()
    if not sql_upper.startswith("SELECT"):
        raise ValueError("只允许SELECT查询")
    dangerous = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE", "EXEC", "INTO OUTFILE"]
    for kw in dangerous:
        if re.search(rf"\b{kw}\b", sql_upper):
            raise ValueError(f"禁止使用 {kw} 操作")
    return sql


def _parse_llm_response(content: str) -> dict:
    content = content.strip()
    if content.startswith("```"):
        content = re.sub(r"```(?:json)?", "", content).strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        sql_match = re.search(r'"sql"\s*:\s*"([^"]+)"', content)
        exp_match = re.search(r'"explanation"\s*:\s*"([^"]+)"', content)
        if sql_match:
            return {
                "sql": sql_match.group(1),
                "explanation": exp_match.group(1) if exp_match else "查询结果",
            }
    raise ValueError("无法解析LLM返回结果")


def _execute_nl2sql(user_query: str, sql: str, explanation: str, db: Session) -> dict:
    sql = sql.strip().rstrip(";")
    try:
        sql = _validate_sql(sql)
    except ValueError as e:
        return {
            "query": user_query, "sql": sql, "result": [],
            "count": 0, "explanation": str(e), "error": True,
        }

    sql_upper = sql.upper()
    if "IS_DELETED" not in sql_upper:
        for kw in ("WHERE",):
            if "WHERE" in sql_upper:
                sql += " AND is_deleted = 0"
                break
        else:
            sql += " WHERE is_deleted = 0"

    sql += " LIMIT 200"

    try:
        result = db.execute(text(sql))
        columns = result.keys()
        rows = [dict(zip(columns, row)) for row in result]
    except Exception as e:
        return {
            "query": user_query, "sql": sql, "result": [],
            "count": 0, "explanation": f"查询执行出错: {str(e)}",
            "error": True,
        }

    return {
        "query": user_query, "sql": sql,
        "result": rows, "count": len(rows),
        "explanation": explanation, "error": False,
    }


def _llm_generate_sql(user_query: str, schema_desc: str) -> tuple[str, str]:
    prompt = SYSTEM_PROMPT_TEMPLATE.format(schema_desc=schema_desc)
    llm = get_llm(temperature=0.1, streaming=False)
    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content=user_query),
    ]
    response = llm.invoke(messages)
    result = _parse_llm_response(response.content)
    return result["sql"], result["explanation"]


# ── Public API ──────────────────────────────────────────────────────

def detect_query_intent(query: str, agent_id: str = "employee_assistant") -> dict:
    """Use LLM to determine if the query is asking for database data."""
    allowed = AGENT_ALLOWED_SCHEMAS.get(agent_id, [])
    if not allowed:
        return {"is_query": False, "target_tables": [], "reason": "当前Agent不支持数据库查询"}

    prompt = INTENT_PROMPT.format(query=query)
    try:
        llm = get_llm(temperature=0.1, streaming=False)
        messages = [
            SystemMessage(content="你是一个查询意图识别助手。只返回JSON。"),
            HumanMessage(content=prompt),
        ]
        resp = llm.invoke(messages)
        result = json.loads(resp.content.strip().removeprefix("```json").removesuffix("```").strip())
        result["target_tables"] = [t for t in result.get("target_tables", []) if t in allowed]
        result["is_query"] = result.get("is_query", False) and bool(result["target_tables"])
        return result
    except Exception:
        return {"is_query": False, "target_tables": [], "reason": "意图识别失败"}


def route_query(user_query: str, db: Session,
                owner_employee_id: Optional[int] = None,
                agent_id: str = "employee_assistant") -> dict:
    """Route a NL query to the appropriate schema based on intent detection."""
    if agent_id not in AGENT_ALLOWED_SCHEMAS:
        return {"query": user_query, "result": [], "count": 0,
                "explanation": "当前Agent不支持数据库查询", "error": True}

    intent = detect_query_intent(user_query, agent_id)
    if not intent.get("is_query"):
        return {"query": user_query, "result": [], "count": 0,
                "explanation": "未检测到数据查询意图", "error": True, "not_a_query": True}

    results = []
    for table in intent["target_tables"]:
        schema = ALL_SCHEMAS.get(table)
        if not schema:
            continue
        try:
            sql, explanation = _llm_generate_sql(user_query, schema)
            result = _execute_nl2sql(user_query, sql, explanation, db)
            if not result.get("error") and result.get("result"):
                results.append(result)
        except Exception:
            pass

    if not results:
        return {"query": user_query, "result": [], "count": 0,
                "explanation": "未找到相关数据，请换个问题试试", "error": False}

    combined = {
        "query": user_query,
        "result": [],
        "count": 0,
        "explanation": f"共查询 {len(results)} 个数据表",
        "error": False,
    }
    for r in results:
        combined["result"].extend(r.get("result", []))
        combined["count"] += r.get("count", 0)
    return combined


def nl2sql_query(user_query: str, db: Session, owner_employee_id: int) -> dict:
    """NL2SQL query for CRM leads, scoped to the given employee."""
    sql, explanation = _llm_generate_sql(user_query, CRM_SCHEMA_DESCRIPTION)

    sql_upper = sql.upper()
    if "OWNER_EMPLOYEE_ID" not in sql_upper:
        if "WHERE" in sql_upper:
            where_clause = sql[sql_upper.index("WHERE"):]
            table_alias = ""
            from_match = re.search(r"FROM\s+(\w+)\s+(\w+)", sql_upper)
            if from_match:
                table_alias = from_match.group(2) + "."
            new_where = f" WHERE {table_alias}owner_employee_id = {owner_employee_id} AND " + where_clause[len("WHERE "):].lstrip()
            sql = sql[:sql_upper.index("WHERE")] + new_where
        else:
            from_match = re.search(r"FROM\s+(\w+)", sql)
            if from_match:
                table = from_match.group(1)
                sql = re.sub(r"FROM\s+" + re.escape(table), f"FROM {table}", sql, count=1)
                sql += f" WHERE owner_employee_id = {owner_employee_id}"

    return _execute_nl2sql(user_query, sql, explanation, db)


def nl2sql_query_student(user_query: str, db: Session,
                         owner_employee_id: Optional[int] = None) -> dict:
    """NL2SQL query for student-related questions. If owner_employee_id given, scope by dept."""
    result = route_query(user_query, db, owner_employee_id, agent_id="employee_assistant")
    if not result.get("error") and result.get("count", 0) > 0:
        return result

    sql, explanation = _llm_generate_sql(user_query, STUDENT_SCHEMA_DESCRIPTION)
    return _execute_nl2sql(user_query, sql, explanation, db)


def build_nl2sql_prompt(sql_result: dict) -> str:
    """Build the extra prompt text to inject into system_prompt."""
    if sql_result.get("error"):
        return ""
    if sql_result.get("not_a_query"):
        return ""

    rows = sql_result.get("result", [])
    if not rows:
        return ""

    return (
        "\n\n以下是从数据库查询到的实时数据结果，请用口语化的方式向用户清晰呈现：\n\n"
        f"===== 查询结果 =====\n"
        f"查询说明：{sql_result.get('explanation', '')}\n"
        f"数据行数：{sql_result['count']}\n"
        f"查询数据：\n{json.dumps(rows, ensure_ascii=False, indent=2)}\n"
        "=====================\n\n"
        "请根据以上数据回答用户的问题。按以下结构组织回答：\n"
        "1. 先说结论（总览）\n"
        "2. 再展开具体数据（如果有分组，按类别说明）\n"
        "3. 给出简要分析或建议\n"
        "注意：所有数据必须基于查询结果，不要自行编造。\n"
    )
