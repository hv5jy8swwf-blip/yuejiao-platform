from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
import uuid
import json

from app.db.base import get_db
from app.core.security import require_user_id, get_current_user_id
from app.core.permissions import require_permissions
from app.core.llm import get_ai_response
from app.core.agent import get_agent_for_user, get_available_agents, AgentConfig
from app.services.knowledge_service import get_knowledge_context
from app.models.chat_models import ChatSession, ChatMessage, ChatKnowledgeDoc, ChatKnowledgeChunk, ChatFaq
from app.services import nl2sql as nl2sql_service
from app.models.event_models import EventLecture, EventRegistration, CourseProject
from app.models.sys_user import SysUser
from app.models.crm_lead import CrmLead
from app.schemas.chat import ChatSessionCreate, ChatMessageSend, EventCreate, EventRegister, ProjectRecommend, FaqCreate, PublicChatRequest
from app.schemas.common import Response
from app.services.emotion_service import analyze_emotion_from_text
from app.models.student_models import Student

router = APIRouter(tags=["客服Agent"])


def _run_psych_analysis(message_id: int, session_id: int, user_id: int, text: str):
    """Background psych analysis: runs in a daemon thread, gets its own DB session."""
    from app.db.base import SessionLocal
    db = SessionLocal()
    try:
        from app.models.chat_models import ChatMessage
        msg = db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
        if not msg or msg.is_psych_analyzed:
            return
        student = db.query(Student).filter(Student.user_id == user_id).first()
        if not student:
            return
        analyze_emotion_from_text(db, student.id, text, source="chat_ai")
        msg.is_psych_analyzed = 1
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def _inject_nl2sql(content: str, db: Session, agent_id: str, uid: Optional[int] = None) -> tuple[Optional[str], Optional[str]]:
    """Check if message is a data query, run NL2SQL, return (extra_prompt, intent) or (None, None)."""
    result = nl2sql_service.route_query(content, db, owner_employee_id=uid, agent_id=agent_id)
    if result.get("error") or result.get("not_a_query"):
        return None, None
    extra = nl2sql_service.build_nl2sql_prompt(result)
    if not extra:
        return None, None
    intent = f"nl2sql:{result.get('explanation', '')[:50]}"
    return extra, intent


# --- Agent 列表 ---
@router.get("/agents", response_model=Response)
def list_agents(user_id: int = Depends(require_user_id), db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    agents = get_available_agents(user.user_type, user.employee_role)
    return Response(data={
        "agents": [
            {
                "agent_id": a.agent_id,
                "name": a.name,
                "icon": a.icon,
                "gradient": a.gradient,
                "welcome_message": a.welcome_message,
                "description": a.description,
            }
            for a in agents
        ],
        "current_agent": get_agent_for_user(user.user_type, user.employee_role).agent_id,
    })


# --- 会话管理 ---
@router.post("/chat/sessions", response_model=Response)
def create_session(req: ChatSessionCreate, db: Session = Depends(get_db),
                   user_id: Optional[int] = Depends(get_current_user_id)):
    session = ChatSession(
        session_id=f"sess_{uuid.uuid4().hex[:16]}",
        user_type=req.user_type,
        user_id=user_id or req.user_id,
        agent_type=req.agent_type,
        title="新对话",
    )
    db.add(session)
    db.commit()
    return Response(data={
        "session_id": session.session_id,
        "agent_type": session.agent_type,
        "title": session.title,
        "create_time": session.create_time.isoformat() if session.create_time else None,
    })


@router.get("/chat/sessions", response_model=Response)
def list_sessions(page: int = 1, page_size: int = 20, db: Session = Depends(get_db),
                  user_id: int = Depends(require_user_id)):
    q = db.query(ChatSession).filter(ChatSession.user_id == user_id)
    total = q.count()
    sessions = q.order_by(ChatSession.last_message_time.is_(None).asc(), ChatSession.last_message_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "session_id": s.session_id, "title": s.title, "agent_type": s.agent_type,
        "message_count": s.message_count,
        "last_message_time": s.last_message_time.isoformat() if s.last_message_time else None,
        "create_time": s.create_time.isoformat() if s.create_time else None,
    } for s in sessions]})


@router.get("/chat/sessions/{session_id}", response_model=Response)
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return Response(data={
        "session_id": session.session_id, "title": session.title,
        "agent_type": session.agent_type, "message_count": session.message_count,
        "user_type": session.user_type,
        "create_time": session.create_time.isoformat() if session.create_time else None,
    })


@router.delete("/chat/sessions/{session_id}", response_model=Response)
def delete_session(session_id: str, db: Session = Depends(get_db), uid: int = Depends(require_user_id)):
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    db.query(ChatMessage).filter(ChatMessage.session_id == session.id).delete()
    db.delete(session)
    db.commit()
    return Response(message="删除成功")


@router.put("/chat/sessions/{session_id}/agent", response_model=Response)
def switch_agent(session_id: str, agent_type: str, db: Session = Depends(get_db),
                 uid: int = Depends(require_user_id)):
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    session.agent_type = agent_type
    db.commit()
    return Response(data={"agent_type": agent_type}, message="切换成功")


# --- 消息管理 ---
@router.post("/chat/sessions/{session_id}/messages/stream")
async def send_message_stream(session_id: str, req: ChatMessageSend, db: Session = Depends(get_db)):
    from sse_starlette.sse import EventSourceResponse
    from app.core.llm import get_llm, _build_messages
    from app.core.agent import get_agent, AgentConfig
    import json

    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    agent = get_agent(session.agent_type or "customer_service")

    user_msg = ChatMessage(session_id=session.id, role="user", content=req.content)
    db.add(user_msg)
    db.commit()

    if agent.auto_analyze_psych and session.user_type == "STUDENT" and session.user_id:
        import threading
        threading.Thread(
            target=_run_psych_analysis,
            args=(user_msg.id, session.id, session.user_id, req.content),
            daemon=True,
        ).start()

    history = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(ChatMessage.create_time).limit(30).all()

    # Build messages using shared builder (same as non-stream path)
    history_dicts = [{"role": m.role, "content": m.content} for m in history[:-1]]
    active_agent = agent
    nl2sql_extra, _ = _inject_nl2sql(req.content, db, agent.agent_id)
    if nl2sql_extra:
        active_agent = AgentConfig(
            agent_id=agent.agent_id, name=agent.name, icon=agent.icon,
            gradient=agent.gradient, welcome_message=agent.welcome_message,
            description=agent.description,
            system_prompt=agent.system_prompt + nl2sql_extra,
            allowed_categories=agent.allowed_categories,
            auto_analyze_psych=agent.auto_analyze_psych,
        )

    messages = _build_messages(req.content, history_dicts, active_agent)
    llm = get_llm(temperature=0.7, streaming=True)

    async def event_generator():
        message_id = "msg_" + uuid.uuid4().hex[:8]
        yield {"event": "message", "data": json.dumps({"type": "start", "message_id": message_id})}

        full_content = ""
        try:
            from app.core.content_safety import check_content
            safe, reason = check_content(req.content)
            if not safe:
                msg = f"抱歉，您的输入{reason}，请重新表述。"
                yield {"event": "message", "data": json.dumps({"type": "content", "content": msg})}
                full_content = msg
                return

            async for chunk in llm.astream(messages):
                content = chunk.content or ""
                if content:
                    full_content += content
                    yield {"event": "message", "data": json.dumps({"type": "content", "content": content})}

        except Exception:
            full_content = "抱歉，AI服务暂时不可用，请稍后重试。"
            yield {"event": "message", "data": json.dumps({"type": "content", "content": full_content})}

        # Save assistant message before end event
        assistant_msg = ChatMessage(session_id=session.id, role="assistant", content=full_content, intent=f"agent:{agent.agent_id}")
        db.add(assistant_msg)
        session.message_count = (session.message_count or 0) + 2
        session.last_message_time = user_msg.create_time
        db.commit()

        # Guest lead extraction (same as non-stream path)
        if session.user_type == "GUEST" and agent.agent_id == "customer_service":
            try:
                from app.services.lead_judge import extract_lead_from_conversation
                user_msgs = [m.content for m in history if m.role == "user"]
                user_msgs.append(req.content)
                if len(user_msgs) >= 3:
                    info = extract_lead_from_conversation(user_msgs)
                    if info and info.get("customer_name"):
                        dup = None
                        if info.get("phone"):
                            dup = db.query(CrmLead).filter(
                                CrmLead.phone == info["phone"], CrmLead.is_deleted == 0
                            ).first()
                        if not dup:
                            lead = CrmLead(
                                customer_name=info["customer_name"],
                                phone=info.get("phone") or "待补充",
                                education=info.get("education"),
                                target_country=info.get("target_country"),
                                target_project=info.get("target_project"),
                                background_info="\n".join(user_msgs),
                                source="在线客服-游客",
                                status="新增意向",
                                owner_employee_id=1,
                            )
                            db.add(lead)
                            db.commit()
            except Exception:
                pass

        yield {"event": "message", "data": json.dumps({"type": "metadata", "agent": agent.agent_id, "sources": []})}
        yield {"event": "message", "data": json.dumps({"type": "end"})}

    return EventSourceResponse(event_generator())


@router.post("/chat/sessions/{session_id}/messages", response_model=Response)
def send_message(session_id: str, req: ChatMessageSend, db: Session = Depends(get_db)):
    from app.core.agent import get_agent

    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    agent = get_agent(session.agent_type or "customer_service")

    user_msg = ChatMessage(session_id=session.id, role="user", content=req.content)
    db.add(user_msg)
    db.flush()

    if agent.auto_analyze_psych and session.user_type == "STUDENT" and session.user_id:
        import threading
        threading.Thread(
            target=_run_psych_analysis,
            args=(user_msg.id, session.id, session.user_id, req.content),
            daemon=True,
        ).start()

    history = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(ChatMessage.create_time).limit(30).all()
    history_dicts = [{"role": m.role, "content": m.content} for m in history[:-1]]

    active_agent = agent

    nl2sql_extra, nl2sql_intent = _inject_nl2sql(req.content, db, agent.agent_id)
    if nl2sql_extra:
        from app.core.agent import AgentConfig
        active_agent = AgentConfig(
            agent_id=agent.agent_id, name=agent.name, icon=agent.icon,
            gradient=agent.gradient, welcome_message=agent.welcome_message,
            description=agent.description,
            system_prompt=agent.system_prompt + nl2sql_extra,
            allowed_categories=agent.allowed_categories,
            auto_analyze_psych=agent.auto_analyze_psych,
        )

    if agent.agent_id == "lead_judge":
        user_msgs = [m for m in history if m.role == "user"]
        user_count = len(user_msgs) + 1
        total_chars = sum(len(m.content) for m in user_msgs) + len(req.content)
        wants_judge = any(kw in req.content for kw in ["研判", "分析", "评估", "建议", "怎么样", "适合吗", "看看"])
        has_key_info = any(kw in req.content for kw in ["新加坡", "德国", "留学", "移民"])
        enough_info = (user_count >= 3 and total_chars >= 30) or (user_count >= 2 and has_key_info) or wants_judge

        if enough_info:
            try:
                from app.services.lead_judge import judge_customer
                all_info = "\n".join(m.content for m in user_msgs)
                if user_msgs:
                    all_info += "\n" + req.content
                else:
                    all_info = req.content
                judge_result = judge_customer(all_info)
                if judge_result:
                    import json as _json
                    extra = (
                        "\n\n以下是对客户信息的研判结果，请用口语化的方式向用户清晰呈现：\n\n"
                        f"===== 研判结果 =====\n{_json.dumps(judge_result, ensure_ascii=False, indent=2)}\n"
                        "=====================\n\n"
                        "请按以下结构组织你的回复：\n"
                        "1. 先给出总体匹配评分和结论\n"
                        "2. 然后分别介绍新加坡和德国两个产品的匹配情况\n"
                        "3. 最后给出综合建议\n"
                        "注意：评分和产品匹配信息必须基于研判结果，不要自行编造。\n"
                    )
                    from app.core.agent import AgentConfig
                    active_agent = AgentConfig(
                        agent_id=agent.agent_id, name=agent.name, icon=agent.icon,
                        gradient=agent.gradient, welcome_message=agent.welcome_message,
                        description=agent.description,
                        system_prompt=agent.system_prompt + extra,
                        allowed_categories=agent.allowed_categories,
                        auto_analyze_psych=agent.auto_analyze_psych,
                    )
            except Exception:
                pass

    try:
        from app.core.content_safety import check_content
        safe, _ = check_content(req.content)
        if not safe:
            content = "抱歉，您的输入包含违规内容，请重新表述。"
        else:
            content = get_ai_response(req.content, history_dicts, active_agent)
    except Exception:
        content = "抱歉，AI服务暂时不可用，请稍后重试。"

    assistant_msg = ChatMessage(
        session_id=session.id, role="assistant", content=content,
        intent=f"agent:{agent.agent_id}",
    )
    db.add(assistant_msg)

    session.message_count = (session.message_count or 0) + 2
    session.last_message_time = user_msg.create_time
    db.commit()

    # Guest lead extraction: auto-create CRM lead from guest chat
    if session.user_type == "GUEST" and agent.agent_id == "customer_service":
        try:
            from app.services.lead_judge import extract_lead_from_conversation
            user_msgs = [m.content for m in history if m.role == "user"]
            user_msgs.append(req.content)
            if len(user_msgs) >= 3:
                info = extract_lead_from_conversation(user_msgs)
                if info and info.get("customer_name"):
                    dup = None
                    if info.get("phone"):
                        dup = db.query(CrmLead).filter(
                            CrmLead.phone == info["phone"], CrmLead.is_deleted == 0
                        ).first()
                    if not dup:
                        lead = CrmLead(
                            customer_name=info["customer_name"],
                            phone=info.get("phone") or "待补充",
                            education=info.get("education"),
                            target_country=info.get("target_country"),
                            target_project=info.get("target_project"),
                            background_info="\n".join(user_msgs),
                            source="在线客服-游客",
                            status="新增意向",
                            owner_employee_id=1,
                        )
                        db.add(lead)
                        db.commit()
        except Exception:
            pass

    return Response(data={
        "message_id": f"msg_{assistant_msg.id}",
        "role": "assistant",
        "content": content,
        "agent_type": agent.agent_id,
        "intent": f"agent:{agent.agent_id}",
        "sources": [],
        "create_time": assistant_msg.create_time.isoformat() if assistant_msg.create_time else None,
    })


@router.get("/chat/sessions/{session_id}/messages", response_model=Response)
def get_messages(session_id: str, page: int = 1, page_size: int = 50, db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    q = db.query(ChatMessage).filter(ChatMessage.session_id == session.id)
    total = q.count()
    msgs = q.order_by(ChatMessage.create_time).offset((page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": m.id, "role": m.role, "content": m.content, "intent": m.intent,
        "is_psych_analyzed": m.is_psych_analyzed,
        "create_time": m.create_time.isoformat() if m.create_time else None,
    } for m in msgs]})


# === FAQ 管理 ===
@router.get("/chat/faqs", response_model=Response)
def list_faqs(category: Optional[str] = None, keyword: Optional[str] = None,
              page: int = 1, page_size: int = 20, db: Session = Depends(get_db)):
    q = db.query(ChatFaq).filter(ChatFaq.status == "正常")
    if category:
        q = q.filter(ChatFaq.category == category)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(ChatFaq.question.like(like) | ChatFaq.answer.like(like))
    total = q.count()
    faqs = q.order_by(ChatFaq.sort.asc(), ChatFaq.view_count.desc()).offset(
        (page - 1) * page_size).limit(page_size).all()
    return Response(data={"total": total, "page": page, "page_size": page_size, "list": [{
        "id": f.id, "question": f.question, "answer": f.answer,
        "category": f.category, "keywords": f.keywords, "sort": f.sort,
        "view_count": f.view_count, "create_time": f.create_time.isoformat() if f.create_time else None,
    } for f in faqs]})


@router.post("/chat/faqs", response_model=Response)
def create_faq(req: FaqCreate, db: Session = Depends(get_db), uid: int = Depends(require_permissions("chat:knowledge:list"))):
    faq = ChatFaq(**req.model_dump())
    db.add(faq)
    db.commit()
    return Response(data={"id": faq.id}, message="创建成功")


@router.put("/chat/faqs/{faq_id}", response_model=Response)
def update_faq(faq_id: int, req: FaqCreate, db: Session = Depends(get_db),
               uid: int = Depends(require_permissions("chat:knowledge:list"))):
    faq = db.query(ChatFaq).filter(ChatFaq.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ不存在")
    for k, v in req.model_dump(exclude_none=True).items():
        setattr(faq, k, v)
    db.commit()
    return Response(message="更新成功")


@router.delete("/chat/faqs/{faq_id}", response_model=Response)
def delete_faq(faq_id: int, db: Session = Depends(get_db), uid: int = Depends(require_permissions("chat:knowledge:list"))):
    faq = db.query(ChatFaq).filter(ChatFaq.id == faq_id).first()
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ不存在")
    db.delete(faq)
    db.commit()
    return Response(message="删除成功")


# === 对话统计 ===
@router.get("/chat/statistics", response_model=Response)
def chat_statistics(start_date: Optional[str] = None, end_date: Optional[str] = None,
                    db: Session = Depends(get_db), uid: int = Depends(require_permissions("chat:session:list"))):
    from sqlalchemy import func
    q = db.query(ChatSession)
    if start_date:
        q = q.filter(ChatSession.create_time >= start_date)
    if end_date:
        q = q.filter(ChatSession.create_time <= end_date)

    total_sessions = q.count()
    total_messages = db.query(ChatMessage).count()

    # 意图分布（从chat_message的intent字段统计）
    intent_rows = db.query(ChatMessage.intent, func.count(ChatMessage.id).label("cnt")).filter(
        ChatMessage.intent.isnot(None)
    ).group_by(ChatMessage.intent).all()
    intent_distribution = {r.intent: r.cnt for r in intent_rows}

    # 每日趋势（最近30天）
    from datetime import timedelta, datetime
    today = datetime.utcnow().date()
    thirty_days_ago = today - timedelta(days=30)
    daily_rows = db.query(
        func.date(ChatSession.create_time).label("d"),
        func.count(ChatSession.id).label("cnt"),
    ).filter(ChatSession.create_time >= thirty_days_ago).group_by(func.date(ChatSession.create_time)).all()
    daily_trend = [{"date": str(r.d), "count": r.cnt} for r in daily_rows]

    return Response(data={
        "total_sessions": total_sessions,
        "total_messages": total_messages,
        "intent_distribution": intent_distribution,
        "daily_trend": daily_trend,
    })
