# scripts/db_models.py
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

# 导入您项目的 Base 基类
from app.core import Base

# ==========================================
# 1. 用户表 (User)
# ==========================================
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    
    # 关联：一个用户可以有多个对话会话
    sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")

# ==========================================
# 2. 对话会话表 (ChatSession)
# ==========================================
class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String, default="新对话...")
    
    # 🎯 极致精简：直接让数据库底层盖上统一时间戳 (UTC)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    user = relationship("User", back_populates="sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

# ==========================================
# 3. 具体消息表 (ChatMessage)
# ==========================================
class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    role = Column(String)  # 'user' 或 'assistant'
    content = Column(Text) # 聊天正文
    
    # 🎯 同样交给底层数据库打时间戳
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    vector_id = Column(String, nullable=True)
    
    session = relationship("ChatSession", back_populates="messages")

# ==========================================
# 🚀 独立建表脚本 (全异步升级版)
# ==========================================
if __name__ == "__main__":
    import asyncio
    from core import engine

    async def init_models():
        print("正在为【方圆智版】生成极简数据库表结构...")
        # 🎯 异步写法：开启一个连接，让引擎去同步建表
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("建表成功！您的底层记账本已准备就绪。")

    # 启动异步任务
    asyncio.run(init_models())