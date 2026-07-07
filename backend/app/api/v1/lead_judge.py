import os
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.core.security import require_user_id
from app.core.permissions import require_permissions
from app.core.config import settings
from app.models.lead_judge_models import LeadJudgeTask, LeadJudgeResult
from app.schemas.lead_judge import JudgeTaskCreate, JudgeSingle
from app.schemas.common import Response

router = APIRouter(prefix="/lead-judge", tags=["客户研判"])


def _run_judge_pipeline(task_name: str, source_type: str, entries: list, file_path: str | None, db: Session, uid: int):
    from app.services.lead_judge import judge_customer
    task = LeadJudgeTask(
        task_name=task_name, source_type=source_type,
        file_url=f"/uploads/{os.path.basename(file_path)}" if file_path else None,
        total_count=len(entries), status="处理中", create_by=uid,
    )
    db.add(task)
    db.flush()
    success = 0
    fail = 0
    for entry in entries:
        try:
            result = judge_customer(entry["content"])
            judge_result = LeadJudgeResult(
                task_id=task.id,
                customer_name=result.get("customer_name", entry["name"]),
                raw_data={"content": entry["content"]},
                extracted_info=result.get("profile", {}),
                match_score=result.get("match_score", 0),
                match_result=result.get("match_result", "待确认"),
                judge_reason=result.get("judge_reason", ""),
                recommended_projects=result.get("recommended_products", []),
            )
            db.add(judge_result)
            success += 1
        except Exception as e:
            db.add(LeadJudgeResult(
                task_id=task.id, customer_name=entry["name"],
                raw_data={"content": entry["content"]},
                match_score=0, match_result="研判失败", judge_reason=str(e),
            ))
            fail += 1
    task.success_count = success
    task.fail_count = fail
    task.status = "已完成"
    db.commit()
    return task


@router.post("/tasks", response_model=Response)
def create_judge_task(req: JudgeTaskCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("lead:judge:list"))):
    if not req.content:
        raise HTTPException(status_code=400, detail="请提供文本内容")
    task = _run_judge_pipeline(
        req.task_name, req.source_type,
        [{"name": "客户1", "content": req.content}],
        None, db, uid,
    )
    return Response(data={"id": task.id}, message=f"任务完成，成功{task.success_count}条，失败{task.fail_count}条")


@router.post("/tasks/upload", response_model=Response)
def create_judge_task_with_file(
    task_name: str = Form(...),
    source_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    uid: int = Depends(require_permissions("lead:judge:list")),
):
    from app.services.lead_judge import parse_customer_file
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_ext = file.filename.split(".")[-1] if "." in file.filename else "bin"
    file_name = f"{uuid.uuid4().hex}.{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, file_name)
    raw = file.file.read()
    with open(file_path, "wb") as f:
        f.write(raw)
    entries = parse_customer_file(file_path)
    if not entries:
        raise HTTPException(status_code=400, detail="未能从文件中解析出客户信息")
    task = _run_judge_pipeline(task_name, source_type, entries, file_path, db, uid)
    return Response(data={"id": task.id}, message=f"任务完成，成功{task.success_count}条，失败{task.fail_count}条")


@router.get("/tasks", response_model=Response)
def list_judge_tasks(db: Session = Depends(get_db), uid: int = Depends(require_permissions("lead:judge:list"))):
    tasks = db.query(LeadJudgeTask).order_by(LeadJudgeTask.create_time.desc()).all()
    return Response(data=[{
        "id": t.id, "task_name": t.task_name, "source_type": t.source_type,
        "total_count": t.total_count, "success_count": t.success_count,
        "fail_count": t.fail_count, "status": t.status,
        "create_time": t.create_time.isoformat() if t.create_time else None,
    } for t in tasks])


@router.get("/tasks/{task_id}", response_model=Response)
def get_judge_task(task_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("lead:judge:list"))):
    task = db.query(LeadJudgeTask).filter(LeadJudgeTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return Response(data={
        "id": task.id, "task_name": task.task_name, "source_type": task.source_type,
        "file_url": task.file_url, "total_count": task.total_count,
        "success_count": task.success_count, "fail_count": task.fail_count,
        "status": task.status, "error_msg": task.error_msg,
        "create_time": task.create_time.isoformat() if task.create_time else None,
    })


@router.get("/tasks/{task_id}/results", response_model=Response)
def list_judge_results(task_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("lead:judge:list"))):
    results = db.query(LeadJudgeResult).filter(LeadJudgeResult.task_id == task_id).all()
    return Response(data=[{
        "id": r.id, "customer_name": r.customer_name, "match_score": r.match_score,
        "match_result": r.match_result, "judge_reason": r.judge_reason,
        "recommended_projects": r.recommended_projects,
        "is_converted": r.is_converted,
    } for r in results])


@router.post("/single", response_model=Response)
def single_judge(req: JudgeSingle, db: Session = Depends(get_db), uid: int = Depends(require_permissions("lead:judge:list"))):
    from app.services.lead_judge import judge_customer
    result = judge_customer(req.content)

    profile = result.get("profile", {})
    recommended_products = result.get("recommended_products", [])
    judge_result = LeadJudgeResult(
        customer_name=result.get("customer_name", "未知"),
        raw_data={"content": req.content},
        extracted_info=profile,
        match_score=result.get("match_score", 0),
        match_result=result.get("match_result", "待确认"),
        judge_reason=result.get("judge_reason", ""),
        recommended_projects=recommended_products,
    )
    db.add(judge_result)
    db.commit()

    return Response(data={
        "id": judge_result.id,
        "customer_name": judge_result.customer_name,
        "profile": profile,
        "match_score": result.get("match_score"),
        "match_result": result.get("match_result"),
        "judge_reason": result.get("judge_reason"),
        "recommended_products": recommended_products,
    })


@router.post("/results/{result_id}/convert", response_model=Response)
def convert_result(result_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("lead:judge:list"))):
    result = db.query(LeadJudgeResult).filter(LeadJudgeResult.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="研判结果不存在")
    if result.is_converted:
        raise HTTPException(status_code=400, detail="已转化")

    from app.models.crm_lead import CrmLead
    lead = CrmLead(
        customer_name=result.customer_name or "待定",
        phone="待补充",
        owner_employee_id=uid,
        background_info=str(result.raw_data),
        status="新增意向",
    )
    db.add(lead)
    db.flush()
    result.is_converted = 1
    result.converted_lead_id = lead.id
    db.commit()
    return Response(data={"lead_id": lead.id}, message="转化成功")
