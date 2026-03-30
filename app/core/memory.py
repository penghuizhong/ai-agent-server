# app/core/memory.py
import logging
from contextlib import asynccontextmanager

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.store.postgres import AsyncPostgresStore
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool


# 引入咱们自己的总电闸
from core import settings

logger = logging.getLogger("FYZB_Memory")

def get_postgres_connection_string() -> str:
    """提取原汁原味的 psycopg 连接串"""
    return (
        f"postgresql://{settings.POSTGRES_USER}:"
        f"{settings.POSTGRES_PASSWORD}@"
        f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/"
        f"{settings.POSTGRES_DB}"
    )

@asynccontextmanager
async def get_agent_saver():
    """
    获取 Agent 的短期记忆库 (Saver)
    用于保存当前会话 (thread_id) 的上下文
    """
    async with AsyncConnectionPool(
        get_postgres_connection_string(),
        min_size=1,
        max_size=5, # 记忆库连接池不需要太大
        kwargs={
            "autocommit": True, 
            "row_factory": dict_row, 
            "application_name": "fyzb_agent_saver"
        },
        check=AsyncConnectionPool.check_connection,
    ) as pool:
        try:
            # 实例化检查点保存器
            checkpointer = AsyncPostgresSaver(pool)
            # 自动在数据库里建相关的记忆表 (checkpoints 等)
            await checkpointer.setup()
            yield checkpointer
        finally:
            await pool.close()

@asynccontextmanager
async def get_agent_store():
    """
    获取 Agent 的长期记忆库 (Store)
    用于跨会话保存用户的打版偏好、历史习惯等
    """
    async with AsyncConnectionPool(
        get_postgres_connection_string(),
        min_size=1,
        max_size=5,
        kwargs={
            "autocommit": True, 
            "row_factory": dict_row, 
            "application_name": "fyzb_agent_store"
        },
        check=AsyncConnectionPool.check_connection,
    ) as pool:
        try:
            store = AsyncPostgresStore(pool)
            # 自动建长期记忆表
            await store.setup()
            yield store
        finally:
            await pool.close()