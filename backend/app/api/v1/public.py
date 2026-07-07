from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid

from app.db.base import get_db
from app.core.llm import get_ai_response
from app.core.agent import get_agent
from app.models.chat_models import ChatSession, ChatMessage
from app.schemas.chat import PublicChatRequest
from app.schemas.common import Response

router = APIRouter(prefix="/public", tags=["公开接口"])


@router.post("/chat", response_model=Response)
def public_chat(req: PublicChatRequest, db: Session = Depends(get_db)):
    agent = get_agent("customer_service")

    if req.session_id:
        session = db.query(ChatSession).filter(
            ChatSession.session_id == req.session_id,
            ChatSession.user_type == "GUEST",
        ).first()
        if not session:
            raise HTTPException(status_code=404, detail="会话不存在或已过期")
    else:
        session_id = f"sess_{uuid.uuid4().hex[:16]}"
        session = ChatSession(
            session_id=session_id,
            user_type="GUEST",
            agent_type="customer_service",
            title="游客咨询",
        )
        db.add(session)
        db.flush()

    user_msg = ChatMessage(session_id=session.id, role="user", content=req.content)
    db.add(user_msg)
    db.flush()

    history = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(ChatMessage.create_time).limit(20).all()
    history_dicts = [{"role": m.role, "content": m.content} for m in history[:-1]]

    try:
        content = get_ai_response(req.content, history_dicts, agent)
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

    return Response(data={
        "session_id": session.session_id,
        "message_id": f"msg_{assistant_msg.id}",
        "role": "assistant",
        "content": content,
        "agent_type": "customer_service",
    }, message="success")
