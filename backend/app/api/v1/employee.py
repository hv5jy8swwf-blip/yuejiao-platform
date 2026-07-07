from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.models.employee_models import EmployeeDailyReport
from app.models.student_models import StudentScore
from app.models.sys_user import SysUser
from app.models.sys_dept import SysDept
from app.schemas.employee import DailyReportCreate, DailyReportAiGenerate, OrgQuery, ScoreCreate
from app.schemas.common import Response
from app.core.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage
import json

router = APIRouter(prefix="/employee", tags=["企业智能助手"])


def _generate_daily_summary(raw_text: str) -> dict:
    prompt = (
        "你是一个日报助理。将以下日报内容结构化提取，返回JSON格式：\n"
        "{\n"
        '  "summary": "结构化摘要（用【】分小节）",\n'
        '  "categories": {"customer_follow": 客户跟进数量, "internal_affairs": 内部事务数量, "learning": 学习成长数量}\n'
        "}\n"
        "只返回JSON，不要其他内容。\n\n"
        f"日报内容：{raw_text}"
    )
    try:
        llm = get_llm(temperature=0.3)
        messages = [SystemMessage(content="你是一个日报处理助手。"), HumanMessage(content=prompt)]
        resp = llm.invoke(messages)
        return json.loads(resp.content.strip().removeprefix("```json").removesuffix("```").strip())
    except Exception:
        return {"summary": raw_text, "categories": {"customer_follow": 0, "internal_affairs": 0, "learning": 0}}


# --- 日报管理 ---
@router.get("/daily-reports", response_model=Response)
def list_daily_reports(page: int = 1, page_size: int = 20, employee_id: Optional[int] = None,
                       start_date: Optional[str] = None, end_date: Optional[str] = None,
                        db: Session = Depends(get_db), uid: int = Depends(require_permissions("employee:daily:list"))):
    emp_id = employee_id or uid
    q = db.query(EmployeeDailyReport).filter(EmployeeDailyReport.employee_id == emp_id)
    if start_date:
        q = q.filter(EmployeeDailyReport.report_date >= start_date)
    if end_date:
        q = q.filter(EmployeeDailyReport.report_date <= end_date)
    total = q.count()
    reports = q.order_by(EmployeeDailyReport.report_date.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": r.id, "report_date": r.report_date.isoformat() if r.report_date else None,
        "content": r.content, "ai_summary": r.ai_summary,
        "work_categories": r.work_categories, "status": r.status,
        "create_time": r.create_time.isoformat() if r.create_time else None,
    } for r in reports]})


@router.get("/daily-reports/{report_id}", response_model=Response)
def get_daily_report(report_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("employee:daily:list"))):
    report = db.query(EmployeeDailyReport).filter(EmployeeDailyReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="日报不存在")
    return Response(data={
        "id": report.id, "report_date": report.report_date.isoformat() if report.report_date else None,
        "content": report.content, "ai_summary": report.ai_summary,
        "work_categories": report.work_categories, "status": report.status,
    })


@router.post("/daily-reports", response_model=Response)
def create_daily_report(req: DailyReportCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("employee:daily:list"))):
    ai_result = _generate_daily_summary(req.content)
    report = EmployeeDailyReport(
        employee_id=uid,
        report_date=req.report_date,
        content=req.content,
        ai_summary=ai_result.get("summary", req.content),
        work_categories=ai_result.get("categories"),
        status="已提交",
    )
    db.add(report)
    db.commit()
    return Response(data={"id": report.id}, message="日报提交成功")


@router.post("/daily-reports/ai-generate", response_model=Response)
def ai_generate_daily(req: DailyReportAiGenerate, db: Session = Depends(get_db),
                      uid: int = Depends(require_permissions("employee:daily:list"))):
    import datetime
    rdate = req.report_date or datetime.date.today().isoformat()
    ai_result = _generate_daily_summary(req.content)
    report = EmployeeDailyReport(
        employee_id=uid, report_date=rdate, content=req.content,
        ai_summary=ai_result.get("summary", req.content),
        work_categories=ai_result.get("categories"),
        status="已提交",
    )
    db.add(report)
    db.commit()
    return Response(data={
        "report_date": rdate, "content": req.content,
        "ai_summary": report.ai_summary, "work_categories": report.work_categories,
    })


@router.get("/daily-reports/summary", response_model=Response)
def daily_summary(type: str = Query(pattern=r"^(daily|weekly)$"), date: str = ...,
                  dept_id: Optional[int] = None, db: Session = Depends(get_db),
                  uid: int = Depends(require_permissions("employee:daily:list"))):
    from datetime import datetime as dt, timedelta
    report_date = dt.strptime(date, "%Y-%m-%d").date()
    if type == "weekly":
        start = report_date - timedelta(days=report_date.weekday())
        end = start + timedelta(days=6)
    else:
        start = end = report_date

    q = db.query(EmployeeDailyReport).filter(
        EmployeeDailyReport.report_date >= start,
        EmployeeDailyReport.report_date <= end,
    )
    if dept_id:
        emp_ids = [u.id for u in db.query(SysUser).filter(SysUser.dept_id == dept_id).all()]
        q = q.filter(EmployeeDailyReport.employee_id.in_(emp_ids))

    reports = q.order_by(EmployeeDailyReport.report_date.desc()).all()
    total_reports = len(reports)

    all_contents = "\n\n".join(f"[{r.report_date}] {r.content}" for r in reports[:20])
    highlights = ""
    if all_contents:
        try:
            llm = get_llm(temperature=0.3)
            msg = SystemMessage(content="你是一个管理助手。从以下日报中提取核心进展、风险问题和团队亮点，用简短的3-5条概括。")
            resp = llm.invoke([msg, HumanMessage(content=all_contents)])
            highlights = resp.content
        except Exception:
            highlights = "汇总生成失败"

    return Response(data={
        "type": type, "date": date, "summary": highlights,
        "total_reports": total_reports,
        "key_highlights": [h.strip() for h in highlights.split("\n") if h.strip()[:1].isdigit()] if highlights else [],
    })


# --- 组织查询 ---
@router.post("/org/query", response_model=Response)
def org_query(req: OrgQuery, db: Session = Depends(get_db), uid: int = Depends(require_permissions("employee:daily:list"))):
    from app.services.nl2sql import _llm_generate_sql, _execute_nl2sql
    schema = """
表名: sys_user (系统用户表)
字段: id(BIGINT), username(VARCHAR), real_name(VARCHAR), user_type(VARCHAR: ADMIN/EMPLOYEE/STUDENT), employee_role(VARCHAR), dept_id(BIGINT), email(VARCHAR), phone(VARCHAR), status(VARCHAR), create_time(DATETIME), is_deleted(SMALLINT)

表名: sys_dept (部门表)
字段: id(BIGINT), dept_name(VARCHAR), dept_code(VARCHAR), parent_id(BIGINT), leader(VARCHAR), phone(VARCHAR), status(VARCHAR)

关联: sys_user.dept_id = sys_dept.id
"""
    try:
        sql, explanation = _llm_generate_sql(req.query, schema)
        result = _execute_nl2sql(req.query, sql, explanation, db)
    except Exception as e:
        result = {"query": req.query, "result": str(e), "count": 0, "explanation": "查询失败", "error": True}
    return Response(data=result)
