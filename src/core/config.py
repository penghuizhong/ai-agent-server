# app/core/config.py
from functools import lru_cache
from pydantic import SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    所有配置项统一在这里管理。
    pydantic-settings 会自动按优先级读取：
      环境变量 > .env 文件 > 下面定义的默认值
    不需要 load_dotenv() 或 os.getenv()，BaseSettings 已内置。
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── 1. 服务器基础 ─────────────────────────────────────
    MODE: str = "dev"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    GRACEFUL_SHUTDOWN_TIMEOUT: int = 30
    LOG_LEVEL: str = "INFO"
    SERVER_URL: str = "http://127.0.0.1:8000"

    # ── 2. 安全 ───────────────────────────────────────────
    SECRET_KEY: SecretStr = SecretStr("change-me-in-production")

    # ── 3. PostgreSQL ─────────────────────────────────────
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: SecretStr = SecretStr("postgres")   # ← SecretStr 防泄露
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "fyzb"
    POSTGRES_APPLICATION_NAME: str = "fyzb"

    # ── 4. 连接池 ─────────────────────────────────────────
    DB_POOL_MIN_SIZE: int = 1
    DB_POOL_MAX_SIZE: int = 10
    MEMORY_POOL_MAX_SIZE: int = 5

    # ── 5. 大模型 ─────────────────────────────────────────
    DEEPSEEK_API_KEY: SecretStr | None = None              # ← SecretStr
    DEEPSEEK_API_BASE: str = "https://api.deepseek.com"
    AGENT_MODEL: str = "deepseek-chat"
    DEFAULT_MODEL: str = "deepseek-chat"

    # ── 6. 计算属性：数据库连接串 ─────────────────────────

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """SQLAlchemy 异步连接串（psycopg3 驱动）"""
        pwd = self.POSTGRES_PASSWORD.get_secret_value()
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{pwd}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @computed_field
    @property
    def PSYCOPG_DSN(self) -> str:
        """LangGraph Saver/Store 用的纯 psycopg 连接串"""
        pwd = self.POSTGRES_PASSWORD.get_secret_value()
        return (
            f"postgresql://{self.POSTGRES_USER}:{pwd}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @computed_field
    @property
    def VECTOR_DB_URL(self) -> str:
        """pgvector 向量库连接串（复用同一个 PostgreSQL 实例）"""
        pwd = self.POSTGRES_PASSWORD.get_secret_value()
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{pwd}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}_vector"
        )

    # ── 7. 工具方法 ───────────────────────────────────────

    def is_dev(self) -> bool:
        return self.MODE == "dev"


# 全局单例，用 lru_cache 保证只实例化一次
# 测试时可以 mock get_settings() 来替换配置
@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()