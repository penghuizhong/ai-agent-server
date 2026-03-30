# app/api/agent.py
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from pydantic import BaseModel
from datetime import datetime, timedelta, timezone

router = APIRouter()


class ChatRequest(BaseModel):
    user_id: int
    session_id: int
    text: str


class SessionCreateRequest(BaseModel):
    user_id: int
    username: str = "zhong_zong"


def get_beijing_time():
    tz_beijing = timezone(timedelta(hours=8))
    return datetime.now(tz_beijing)


def format_time(dt_obj):
    return dt_obj.strftime("%H:%M") if dt_obj else ""


@router.post("/session/create")
async def create_new_session(req: SessionCreateRequest, db: Session = Depends(get_db)):
    """创建新会话"""
    user = db.query(User).filter(User.id == req.user_id).first()
    if not user:
        user = User(id=req.user_id, username=req.username)
        db.add(user)
        db.commit()

    new_session = ChatSession(user_id=user.id, title="新对话...")
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return {"status": "success", "session_id": new_session.id}


@router.post("/chat/stream")
async def chat_stream(req: ChatRequest, db: Session = Depends(get_db)):
    """AI 流式对话"""
    session = db.query(ChatSession).filter(
        ChatSession.id == req.session_id,
        ChatSession.user_id == req.user_id
    ).first()

    if not session:
        raise HTTPException(status_code=403, detail="无权访问此会话或会话不存在")

    msg_count = db.query(ChatMessage).filter(ChatMessage.session_id == session.id).count()
    if msg_count == 0:
        session.title = req.text[:15] + "..."

    user_msg = ChatMessage(session_id=session.id, role="user", content=req.text)
    db.add(user_msg)
    db.commit()

    async def generate():
        full_response = ""
        import asyncio
        fake_reply = f"收到钟总指示：正在处理【{req.text}】的版型分析..."
        for char in fake_reply:
            full_response += char
            yield char
            await asyncio.sleep(0.05)

        ai_msg = ChatMessage(session_id=session.id, role="ai", content=full_response)
        db.add(ai_msg)
        db.commit()

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/sessions/{user_id}")
async def get_user_sessions(user_id: int, db: Session = Depends(get_db)):
    """获取用户会话列表"""
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == user_id
    ).order_by(ChatSession.created_at.desc()).all()
    return [{"id": s.id, "title": s.title, "time": format_time(s.created_at)} for s in sessions]


@router.get("/chat/history")
async def get_chat_history(session_id: int, user_id: int, db: Session = Depends(get_db)):
    """获取聊天记录"""
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="找不到该会话")

    logs = db.query(ChatMessage).filter(
        ChatMessage.session_id == session.id
    ).order_by(ChatMessage.timestamp.desc()).limit(50).all()
    return {
        "status": "success",
        "history": [{"id": log.id, "role": log.role, "content": log.content, "time": format_time(log.timestamp)} for log in reversed(logs)]
    }


@router.delete("/session/{session_id}")
async def delete_session(session_id: int, user_id: int, db: Session = Depends(get_db)):
    """删除会话"""
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    db.delete(session)
    db.commit()
    return {"status": "success", "message": "会话已删除"}
