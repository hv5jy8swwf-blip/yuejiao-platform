import json
import datetime
from typing import Optional
from sqlalchemy.orm import Session
from langchain_core.messages import SystemMessage, HumanMessage

from app.core.llm import get_llm
from app.models.student_models import StudentPsychProfile, StudentPsychAlert, Student
from app.models.sys_user import SysUser


def _recompute_risk_level(score: int, history: list) -> str:
    if score < 30:
        return "高风险"
    if score < 50:
        return "中风险"
    if score < 70:
        return "低风险"
    if len(history) >= 3:
        recent = [h["score"] for h in history[-3:]]
        if all(recent[i] >= recent[i + 1] for i in range(len(recent) - 1)):
            return "低风险"
    return "正常"


def _get_or_create_profile(db: Session, student_id: int) -> StudentPsychProfile:
    profile = db.query(StudentPsychProfile).filter(
        StudentPsychProfile.student_id == student_id
    ).first()
    if not profile:
        profile = StudentPsychProfile(
            student_id=student_id,
            emotion_score=75,
            risk_level="正常",
            emotion_history=[],
            total_interaction_count=0,
        )
        db.add(profile)
        db.flush()
    return profile


def submit_emotion_feedback(
    db: Session,
    student_id: int,
    score: int,
    tag: Optional[str] = None,
    source: str = "teacher",
    remark: Optional[str] = None,
) -> StudentPsychProfile:
    profile = _get_or_create_profile(db, student_id)
    now = datetime.datetime.now()

    profile.emotion_score = score
    if tag:
        profile.latest_emotion_tag = tag
    profile.last_interaction_time = now
    profile.total_interaction_count = (profile.total_interaction_count or 0) + 1

    history = profile.emotion_history or []
    history.append({
        "score": score,
        "tag": tag or "",
        "source": source,
        "remark": remark or "",
        "time": now.isoformat(),
    })
    profile.emotion_history = history
    profile.risk_level = _recompute_risk_level(score, history)
    db.flush()

    if score < 40:
        existing = db.query(StudentPsychAlert).filter(
            StudentPsychAlert.student_id == student_id,
            StudentPsychAlert.status == "未处理",
        ).first()
        if not existing:
            alert = StudentPsychAlert(
                student_id=student_id,
                trigger_source=source,
                trigger_reason=f"情绪评分{score}分{'，' + remark if remark else ''}",
                risk_level=profile.risk_level,
                status="未处理",
            )
            db.add(alert)
            db.flush()
            student = db.query(Student).filter(Student.id == student_id).first()
            if student:
                user = db.query(SysUser).filter(SysUser.id == student.user_id).first()
                if user and user.email:
                    from app.utils.email import EmailService
                    try:
                        EmailService.send_alert_notification(user.email, student.real_name, profile.risk_level)
                    except Exception:
                        pass

    db.commit()
    return profile


def analyze_emotion_from_text(
    db: Session,
    student_id: int,
    text: str,
    source: str = "ai",
) -> dict:
    prompt = (
        "请分析以下文本中的情绪状态，返回JSON格式：\n"
        "{\n"
        '  "score": 0-100之间的整数（100=非常积极, 0=非常消极）,\n'
        '  "tag": "情绪标签（如：焦虑/平静/开心/沮丧/愤怒/期待/压力等）",\n'
        '  "reason": "分析理由"\n'
        "}\n"
        "只返回JSON，不要其他内容。\n\n"
        f"文本内容：\n{text}"
    )
    try:
        llm = get_llm(temperature=0.3, streaming=False)
        messages = [
            SystemMessage(content="你是情绪分析专家，擅长从文本中识别情绪状态并给出评分。"),
            HumanMessage(content=prompt),
        ]
        resp = llm.invoke(messages)
        result_content = resp.content.strip()
        if result_content.startswith("```"):
            result_content = result_content.removeprefix("```json").removeprefix("```").removesuffix("```")
        result = json.loads(result_content)
    except Exception:
        result = {"score": 60, "tag": "无法分析", "reason": "AI分析服务暂时不可用"}

    profile = submit_emotion_feedback(
        db, student_id, result["score"], result.get("tag"), source=source,
        remark=result.get("reason", ""),
    )
    return {
        "score": result["score"],
        "tag": result.get("tag", ""),
        "reason": result.get("reason", ""),
        "emotion_history": profile.emotion_history,
        "risk_level": profile.risk_level,
    }


def get_student_emotion_history(db: Session, student_id: int) -> list:
    profile = db.query(StudentPsychProfile).filter(
        StudentPsychProfile.student_id == student_id
    ).first()
    return profile.emotion_history if profile else []
