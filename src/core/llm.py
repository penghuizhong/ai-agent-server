# app/core/llm.py
from langchain_openai import ChatOpenAI
from core.config import settings

def get_llm() -> ChatOpenAI:
     # ✅ 加一行校验，报错信息更友好
    if not settings.DEEPSEEK_API_KEY:
        raise ValueError("未配置 DEEPSEEK_API_KEY，请在 .env 中添加")
    
    return ChatOpenAI(
        model=settings.AGENT_MODEL,
        temperature=0.5,
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=settings.DEEPSEEK_API_BASE,
    )