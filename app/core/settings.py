# app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr, computed_field

from app.schema.models import AllModelEnum, DeepseekModelName

class Settings(BaseSettings):
    # 让 Pydantic 自动去读根目录下的 .env 文件
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # 1. 基础服务器配置 (吸收了参考代码的精华)
    MODE: str = "dev"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    LOG_LEVEL: str = "INFO"
    
    # 🎯 新增：系统默认大模型 (Pydantic 会自动把字符串转成 Enum)
    DEFAULT_MODEL: AllModelEnum = DeepseekModelName.DEEPSEEK_CHAT

    # 2. 大模型密钥
    OPENAI_API_KEY: SecretStr | None = None

    # 3. PostgreSQL 数据库配置 (为 psycopg3 准备)
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "123456"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "fyzb_db"

    # 🎯 自动拼接出 SQLAlchemy 异步专用的数据库连接串
    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    def is_dev(self) -> bool:
        return self.MODE == "dev"

settings = Settings()