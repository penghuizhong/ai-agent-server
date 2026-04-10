# app/memory/postgres.py 
import logging
from contextlib import asynccontextmanager
from typing import cast

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.store.postgres import AsyncPostgresStore
from psycopg import AsyncConnection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import AsyncConnectionPool

from core.config import settings  # ✅ 修正绝对路径

logger = logging.getLogger(__name__)


def validate_postgres_config() -> None:
    """启动时校验 PostgreSQL 配置是否齐全"""
    required_vars = [
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "POSTGRES_DB",
    ]
    missing = [var for var in required_vars if not getattr(settings, var, None)]
    if missing:
        raise ValueError(
            f"缺少 PostgreSQL 配置项: {', '.join(missing)}，请在 .env 中补充。"
        )

    if settings.DB_POOL_MIN_SIZE > settings.DB_POOL_MAX_SIZE:
        raise ValueError(
            f"DB_POOL_MIN_SIZE ({settings.DB_POOL_MIN_SIZE}) "
            f"不能大于 DB_POOL_MAX_SIZE ({settings.DB_POOL_MAX_SIZE})"
        )


def get_postgres_connection_string() -> str:
    """从 settings 拼接 psycopg 连接串"""
    if not settings.POSTGRES_PASSWORD:
        raise ValueError("POSTGRES_PASSWORD 未配置")
    return (
        f"postgresql://{settings.POSTGRES_USER}:"
        f"{settings.POSTGRES_PASSWORD.get_secret_value()}@"
        f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/"
        f"{settings.POSTGRES_DB}"
    )


def _make_pool(application_name: str) -> AsyncConnectionPool[AsyncConnection[DictRow]]:
    """
    内部工厂：创建带类型注解的连接池。
    显式声明泛型，消除 Pylance 类型报错。
    """
    return AsyncConnectionPool(
        get_postgres_connection_string(),
        min_size=settings.DB_POOL_MIN_SIZE,
        max_size=settings.DB_POOL_MAX_SIZE,
        kwargs={
            "autocommit": True,
            "row_factory": dict_row,
            "application_name": f"{settings.POSTGRES_APPLICATION_NAME}-{application_name}",
        },
        check=AsyncConnectionPool.check_connection,
    )


@asynccontextmanager
async def get_postgres_saver():
    """短期记忆（会话级 Checkpointer）"""
    validate_postgres_config()
    # ✅ 用 async with 管理连接池，不需要 try/finally 手动 close
    async with _make_pool("saver") as pool:
        checkpointer = AsyncPostgresSaver(pool)  # type: ignore[arg-type]
        await checkpointer.setup()
        logger.info("✅ Postgres Saver 就绪")
        yield checkpointer


@asynccontextmanager
async def get_postgres_store():
    """长期记忆（跨会话 Store）"""
    validate_postgres_config()
    async with _make_pool("store") as pool:
        # ✅ cast 正确导入，消除 Pylance 类型报错
        typed_pool = cast(AsyncConnectionPool[AsyncConnection[DictRow]], pool)
        store = AsyncPostgresStore(typed_pool)
        await store.setup()
        logger.info("✅ Postgres Store 就绪")
        yield store