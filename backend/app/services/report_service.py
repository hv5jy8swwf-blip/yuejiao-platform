from datetime import datetime, date, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
import json

from app.models.crm_lead import CrmLead
from app.models.employee_models import EmployeeDailyReport
from app.models.student_models import StudentPsychProfile, StudentPsychAlert, StudentFeedbackTicket
from app.models.sys_user import SysUser
from app.core.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage


def _llm_insight(prompt: str, system: str = "你是一个数据分析助手。") -> str:
    try:
        llm = get_llm(temperature=0.3)
        msgs = [SystemMessage(content=system), HumanMessage(content=prompt)]
        resp = llm.invoke(msgs)
        return resp.content
    except Exception:
        return "AI洞察生成暂时不可用"


def customer_analysis(db: Session, report_date: Optional[str] = None) -> dict:
    rdate = datetime.strptime(report_date, "%Y-%m-%d").date() if report_date else date.today()
    month_start = rdate.replace(day=1)
    prev_month_start = (month_start - timedelta(days=1)).replace(day=1)
    prev_month_end = month_start - timedelta(days=1)

    total = db.query(CrmLead).filter(CrmLead.is_deleted == 0).count()
    this_month = db.query(CrmLead).filter(
        CrmLead.is_deleted == 0, CrmLead.create_time >= month_start).count()
    prev_month = db.query(CrmLead).filter(
        CrmLead.is_deleted == 0,
        CrmLead.create_time >= prev_month_start,
        CrmLead.create_time < month_start).count()

    by_status = {
        r.status: r.cnt for r in db.query(
            CrmLead.status, func.count(CrmLead.id).label("cnt")
        ).filter(CrmLead.is_deleted == 0).group_by(CrmLead.status).all()
    }
    by_country = {
        r.target_country or "未知": r.cnt for r in db.query(
            CrmLead.target_country, func.count(CrmLead.id).label("cnt")
        ).filter(CrmLead.is_deleted == 0, CrmLead.target_country.isnot(None)).group_by(CrmLead.target_country).all()
    }
    by_source = {
        r.source or "未知": r.cnt for r in db.query(
            CrmLead.source, func.count(CrmLead.id).label("cnt")
        ).filter(CrmLead.is_deleted == 0, CrmLead.source.isnot(None)).group_by(CrmLead.source).all()
    }

    insight_prompt = (
        f"客户数据分析报告 ({rdate}):\n"
        f"- 总客户数: {total}\n"
        f"- 本月新增: {this_month} (上月: {prev_month})\n"
        f"- 按状态分布: {json.dumps(by_status, ensure_ascii=False)}\n"
        f"- 按国家分布: {json.dumps(by_country, ensure_ascii=False)}\n"
        f"- 按来源分布: {json.dumps(by_source, ensure_ascii=False)}\n\n"
        "请提供简要的业务洞察，包括趋势分析、风险提示和改进建议。"
    )
    insight = _llm_insight(insight_prompt)

    return {
        "report_type": "customer",
        "report_data": {
            "total": total, "this_month": this_month,
            "prev_month": prev_month, "change_pct": round(
                ((this_month - prev_month) / max(prev_month, 1)) * 100, 1),
            "by_status": by_status, "by_country": by_country, "by_source": by_source,
        },
        "ai_insight": insight,
    }


def daily_summary_report(db: Session, report_date: str, dept_id: Optional[int] = None) -> dict:
    rdate = datetime.strptime(report_date, "%Y-%m-%d").date()
    q = db.query(EmployeeDailyReport).filter(EmployeeDailyReport.report_date == rdate)
    if dept_id:
        emp_ids = [u.id for u in db.query(SysUser).filter(SysUser.dept_id == dept_id).all()]
        q = q.filter(EmployeeDailyReport.employee_id.in_(emp_ids))
    total = q.count()
    reports = q.all()

    all_text = "\n\n".join(
        f"[{u.real_name if (u := db.query(SysUser).filter(SysUser.id == r.employee_id).first()) else '未知'}]\n{r.content}"
        for r in reports[:30]
    )
    insight = ""
    if all_text:
        insight = _llm_insight(
            f"以下是 {report_date} 的{total}份日报汇总，请提取核心进展、共性问题、突出成果：\n\n{all_text}",
            "你是企业管理助手。"
        )

    return {
        "report_type": "daily",
        "report_data": {"report_date": report_date, "total_reports": total, "dept_id": dept_id},
        "ai_insight": insight,
    }


def psych_weekly_report(db: Session, report_date: Optional[str] = None) -> dict:
    rdate = datetime.strptime(report_date, "%Y-%m-%d").date() if report_date else date.today()
    week_start = rdate - timedelta(days=rdate.weekday())
    week_end = week_start + timedelta(days=6)

    total_profiles = db.query(StudentPsychProfile).count()
    risk_counts = {
        r.risk_level: r.cnt for r in db.query(
            StudentPsychProfile.risk_level, func.count(StudentPsychProfile.id).label("cnt")
        ).group_by(StudentPsychProfile.risk_level).all()
    }
    avg_score = db.query(func.avg(StudentPsychProfile.emotion_score)).scalar() or 0

    alerts = db.query(StudentPsychAlert).filter(
        StudentPsychAlert.create_time >= week_start,
        StudentPsychAlert.create_time <= week_end,
    ).all()
    alert_by_level = {}
    for a in alerts:
        alert_by_level[a.risk_level] = alert_by_level.get(a.risk_level, 0) + 1

    insight = _llm_insight(
        f"学生心理健康周报 ({week_start} ~ {week_end}):\n"
        f"- 总画像数: {total_profiles}\n"
        f"- 平均情绪分: {avg_score:.1f}\n"
        f"- 风险分布: {json.dumps(risk_counts, ensure_ascii=False)}\n"
        f"- 本周预警: {len(alerts)}条, 等级分布: {json.dumps(alert_by_level, ensure_ascii=False)}\n\n"
        "请分析整体心理态势，识别需要关注的风险点，给出干预建议。",
        "你是校园心理分析专家。"
    )

    return {
        "report_type": "psych",
        "report_data": {
            "week_start": week_start.isoformat(), "week_end": week_end.isoformat(),
            "total_profiles": total_profiles, "avg_emotion_score": round(avg_score, 1),
            "risk_distribution": risk_counts, "alert_count": len(alerts),
            "alert_by_level": alert_by_level,
        },
        "ai_insight": insight,
    }


def feedback_weekly_report(db: Session, report_date: Optional[str] = None) -> dict:
    rdate = datetime.strptime(report_date, "%Y-%m-%d").date() if report_date else date.today()
    week_start = rdate - timedelta(days=rdate.weekday())
    week_end = week_start + timedelta(days=6)

    q = db.query(StudentFeedbackTicket).filter(
        StudentFeedbackTicket.create_time >= week_start,
        StudentFeedbackTicket.create_time <= week_end,
    )
    total = q.count()

    by_category = {
        r.category: r.cnt for r in q.with_entities(
            StudentFeedbackTicket.category, func.count(StudentFeedbackTicket.id).label("cnt")
        ).group_by(StudentFeedbackTicket.category).all()
    }
    by_status = {
        r.status: r.cnt for r in q.with_entities(
            StudentFeedbackTicket.status, func.count(StudentFeedbackTicket.id).label("cnt")
        ).group_by(StudentFeedbackTicket.status).all()
    }
    avg_satisfaction = db.query(func.avg(StudentFeedbackTicket.satisfaction)).filter(
        StudentFeedbackTicket.satisfaction.isnot(None),
        StudentFeedbackTicket.create_time >= week_start,
        StudentFeedbackTicket.create_time <= week_end,
    ).scalar() or 0

    insight = _llm_insight(
        f"投诉处理周报 ({week_start} ~ {week_end}):\n"
        f"- 总工单数: {total}\n"
        f"- 分类分布: {json.dumps(by_category, ensure_ascii=False)}\n"
        f"- 状态分布: {json.dumps(by_status, ensure_ascii=False)}\n"
        f"- 平均满意度: {avg_satisfaction:.2f}/5\n\n"
        "请分析服务薄弱环节，提出改进建议，识别需要升级处理的疑难案件。",
        "你是客户服务分析专家。"
    )

    return {
        "report_type": "feedback",
        "report_data": {
            "week_start": week_start.isoformat(), "week_end": week_end.isoformat(),
            "total_tickets": total, "by_category": by_category,
            "by_status": by_status, "avg_satisfaction": round(avg_satisfaction, 2),
        },
        "ai_insight": insight,
    }
