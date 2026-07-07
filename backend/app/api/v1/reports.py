from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.models.report_models import ReportRecord
from app.schemas.report import ReportGenerate
from app.schemas.common import Response
from app.services.report_service import (
    customer_analysis, daily_summary_report,
    psych_weekly_report, feedback_weekly_report,
)

router = APIRouter(prefix="/reports", tags=["智能报告"])


@router.post("/generate", response_model=Response)
def generate_report(req: ReportGenerate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("report:list"))):
    generators = {
        "customer": customer_analysis,
        "daily": daily_summary_report,
        "psych": psych_weekly_report,
        "feedback": feedback_weekly_report,
    }
    gen = generators.get(req.report_type)
    if not gen:
        raise HTTPException(status_code=400, detail="不支持的报告类型")

    if req.report_type == "daily":
        result = gen(db, req.report_date)
    else:
        result = gen(db, req.report_date)

    report = ReportRecord(
        report_type=req.report_type,
        report_name=f"{req.report_type}报告-{req.report_date}",
        report_date=req.report_date,
        time_range=req.time_range,
        report_data=result.get("report_data", {}),
        ai_insight=result.get("ai_insight", ""),
        recommendations="",
        create_by=uid,
    )
    db.add(report)
    db.commit()
    return Response(data={"id": report.id, **result}, message="报告生成成功")


@router.get("", response_model=Response)
def list_reports(page: int = 1, page_size: int = 20, report_type: Optional[str] = None,
                 db: Session = Depends(get_db), uid: int = Depends(require_permissions("report:list"))):
    q = db.query(ReportRecord)
    if report_type:
        q = q.filter(ReportRecord.report_type == report_type)
    total = q.count()
    reports = q.order_by(ReportRecord.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": r.id, "report_type": r.report_type, "report_name": r.report_name,
        "report_date": r.report_date.isoformat() if r.report_date else None,
        "create_time": r.create_time.isoformat() if r.create_time else None,
    } for r in reports]})


@router.get("/{report_id}", response_model=Response)
def get_report(report_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("report:list"))):
    report = db.query(ReportRecord).filter(ReportRecord.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    return Response(data={
        "id": report.id, "report_type": report.report_type, "report_name": report.report_name,
        "report_date": report.report_date.isoformat() if report.report_date else None,
        "time_range": report.time_range, "report_data": report.report_data,
        "ai_insight": report.ai_insight, "recommendations": report.recommendations,
        "file_url": report.file_url,
    })


@router.get("/{report_id}/export", response_model=Response)
def export_report(report_id: int, format: str = "html", db: Session = Depends(get_db),
                  uid: int = Depends(require_permissions("report:list"))):
    report = db.query(ReportRecord).filter(ReportRecord.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    import json
    data_html = json.dumps(report.report_data, ensure_ascii=False, indent=2) if report.report_data else "{}"
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>{report.report_name}</title>
<style>
body {{ font-family: 'Microsoft YaHei', sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; color: #333; }}
h1 {{ color: #4f46e5; border-bottom: 2px solid #4f46e5; padding-bottom: 10px; }}
.meta {{ color: #666; font-size: 14px; margin-bottom: 20px; }}
.insight {{ background: #f5f3ff; border-left: 4px solid #4f46e5; padding: 16px 20px; border-radius: 0 8px 8px 0; margin: 20px 0; }}
.insight h3 {{ color: #4f46e5; margin: 0 0 8px; }}
.insight p {{ margin: 0; line-height: 1.7; }}
pre {{ background: #f8f8f8; border: 1px solid #eee; border-radius: 8px; padding: 16px; font-size: 13px; overflow-x: auto; }}
.footer {{ margin-top: 40px; text-align: center; color: #999; font-size: 12px; border-top: 1px solid #eee; padding-top: 20px; }}
</style></head>
<body>
<h1>{report.report_name}</h1>
<div class="meta">类型：{report.report_type} | 日期：{report.report_date or ''}</div>
<div class="insight"><h3>AI 洞察</h3><p>{report.ai_insight or '暂无'}</p></div>
<h3>数据明细</h3>
<pre>{data_html}</pre>
<div class="footer">粤教智能服务平台 · 自动生成</div>
</body></html>"""
    return Response(data={
        "content": html,
        "format": "html",
        "file_url": None,
    }, message="导出成功")


# 快捷报告接口（实时生成，不入库）
@router.get("/customer-analysis", response_model=Response)
def quick_customer_analysis(report_date: Optional[str] = None,
                            db: Session = Depends(get_db), uid: int = Depends(require_permissions("report:list"))):
    from datetime import date
    result = customer_analysis(db, report_date or date.today().isoformat())
    return Response(data=result)


@router.get("/daily-summary", response_model=Response)
def quick_daily_summary(report_date: Optional[str] = None, dept_id: Optional[int] = None,
                        db: Session = Depends(get_db), uid: int = Depends(require_permissions("report:list"))):
    from datetime import date
    result = daily_summary_report(db, report_date or date.today().isoformat(), dept_id)
    return Response(data=result)


@router.get("/psych-weekly", response_model=Response)
def quick_psych_weekly(report_date: Optional[str] = None,
                       db: Session = Depends(get_db), uid: int = Depends(require_permissions("report:list"))):
    from datetime import date
    result = psych_weekly_report(db, report_date or date.today().isoformat())
    return Response(data=result)


@router.get("/feedback-weekly", response_model=Response)
def quick_feedback_weekly(report_date: Optional[str] = None,
                          db: Session = Depends(get_db), uid: int = Depends(require_permissions("report:list"))):
    from datetime import date
    result = feedback_weekly_report(db, report_date or date.today().isoformat())
    return Response(data=result)
