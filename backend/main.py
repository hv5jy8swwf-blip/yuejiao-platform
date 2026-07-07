import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.db.base import engine, Base, SessionLocal
from app.api.v1 import auth, system, chat, events, crm, employee, student, lead_judge, reports, common, knowledge, public, agents, profile, social


import threading
import time
import logging

logger = logging.getLogger("psych_scheduler")


def _batch_analyze_unanalyzed_messages():
    """后台线程：每30分钟扫描一次学生未分析的聊天消息并批量分析。"""
    while True:
        try:
            db = SessionLocal()
            try:
                from datetime import datetime, timedelta
                from app.models.chat_models import ChatSession, ChatMessage
                from app.models.student_models import Student
                from app.core.agent import get_agent
                from app.services.emotion_service import analyze_emotion_from_text

                cutoff = datetime.utcnow() - timedelta(hours=1)
                # 找到最近1小时有消息的学生会话
                student_sessions = db.query(ChatSession).filter(
                    ChatSession.user_type == "STUDENT",
                    ChatSession.last_message_time >= cutoff,
                ).all()

                analyzed_count = 0
                for sess in student_sessions:
                    agent = get_agent(sess.agent_type or "customer_service")
                    if not agent.auto_analyze_psych:
                        continue
                    student = db.query(Student).filter(
                        Student.user_id == sess.user_id
                    ).first()
                    if not student:
                        continue
                    # 找该会话中未分析的学生消息
                    unanalyzed = db.query(ChatMessage).filter(
                        ChatMessage.session_id == sess.id,
                        ChatMessage.role == "user",
                        ChatMessage.is_psych_analyzed == 0,
                    ).limit(10).all()
                    for msg in unanalyzed:
                        try:
                            analyze_emotion_from_text(
                                db, student.id, msg.content, source="chat_ai_batch"
                            )
                            msg.is_psych_analyzed = 1
                            analyzed_count += 1
                        except Exception:
                            pass
                    db.commit()
                if analyzed_count:
                    logger.info(f"定时扫描：分析了 {analyzed_count} 条消息的心理状况")
            except Exception:
                db.rollback()
            finally:
                db.close()
        except Exception:
            pass
        time.sleep(1800)  # 30分钟


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    from app.db.init_data import init_database
    db = SessionLocal()
    try:
        init_database(db)
    finally:
        db.close()
    thread = threading.Thread(target=_batch_analyze_unanalyzed_messages, daemon=True)
    thread.start()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="粤教智能服务平台 API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_PREFIX = "/api/v1"

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(system.router, prefix=API_PREFIX)
app.include_router(chat.router, prefix=API_PREFIX)
app.include_router(events.router, prefix=API_PREFIX)
app.include_router(crm.router, prefix=API_PREFIX)
app.include_router(employee.router, prefix=API_PREFIX)
app.include_router(student.router, prefix=API_PREFIX)
app.include_router(lead_judge.router, prefix=API_PREFIX)
app.include_router(reports.router, prefix=API_PREFIX)
app.include_router(common.router, prefix=API_PREFIX)
app.include_router(knowledge.router, prefix=API_PREFIX)
app.include_router(public.router, prefix=API_PREFIX)
app.include_router(agents.router, prefix=API_PREFIX)
app.include_router(profile.router, prefix=API_PREFIX)
app.include_router(social.router, prefix=API_PREFIX)

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": str(exc), "data": None, "timestamp": 0},
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
