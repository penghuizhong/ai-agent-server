# app/core/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# 引入您刚才写好的配置总闸
from core import settings

# 🎯 核心 1：使用异步引擎 (create_async_engine)
engine = create_async_engine(
    settings.DATABASE_URL, 
    pool_pre_ping=True, 
    echo=False # 生产环境关掉 SQL 打印，提高速度
)

# 🎯 核心 2：使用异步会话工厂 (async_sessionmaker)
AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    autocommit=False, 
    autoflush=False
)

Base = declarative_base()

# 🎯 核心 3：供 API 调用的异步依赖 (async def)
async def get_db():
    """异步获取数据库会话，供所有 API 路由调用"""
    async with AsyncSessionLocal() as db:
        try:
            yield db
        finally:
            await db.close() # 严厉回收，防止内存泄漏