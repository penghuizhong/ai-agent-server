# app/core/llm.py
from functools import cache
from typing import TypeAlias

from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama

from app.core.settings import settings
from app.schema.models import (
    AllModelEnum,
    OpenAIModelName,
    DeepseekModelName,
    OllamaModelName,
)

# 建立模型名称映射表
_MODEL_TABLE = (
    {m: m.value for m in OpenAIModelName}
    | {m: m.value for m in DeepseekModelName}
    | {m: m.value for m in OllamaModelName}
)

# 定义返回的类型别名，方便代码提示
ModelT: TypeAlias = ChatOpenAI | ChatOllama

@cache
def get_model(model_name: AllModelEnum) -> ModelT:
    """
    大模型获取工厂 (单例模式，@cache 保证同一个模型只实例化一次)
    """
    api_model_name = _MODEL_TABLE.get(model_name)
    if not api_model_name:
        raise ValueError(f"不支持的模型类型: {model_name}")

    # 1. 组装 OpenAI 战车
    if isinstance(model_name, OpenAIModelName):
        return ChatOpenAI(
            model=api_model_name, 
            temperature=0.5, 
            streaming=True,
            api_key=settings.OPENAI_API_KEY # 假设您的 settings 里配了它
        )
        
    # 2. 组装 DeepSeek 战车 (直接复用 OpenAI 的客户端，极其轻量)
    if isinstance(model_name, DeepseekModelName):
        return ChatOpenAI(
            model=api_model_name,
            temperature=0.5,
            streaming=True,
            openai_api_base="https://api.deepseek.com",
            openai_api_key=settings.DEEPSEEK_API_KEY, # 在 settings 里配置
        )
        
    # 3. 组装本地 Ollama 战车
    if isinstance(model_name, OllamaModelName):
        return ChatOllama(
            model=api_model_name, 
            temperature=0.5,
            # 如果配置了局域网地址就用，否则默认 localhost
            base_url=getattr(settings, "OLLAMA_BASE_URL", "http://localhost:11434") 
        )

    raise ValueError(f"未能初始化模型: {model_name}")