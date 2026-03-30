# app/service/service.py
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, APIRouter, Request
from fastapi.middleware.cors import CORSMiddleware

# 🎯 引入咱们打磨好的核心引擎与记忆库
from app.core.llm import get_model
from app.core.memory import get_agent_saver, get_agent_store

# 🎯 引入最严密的前后端数据合同
from app.schema import UserInput, ChatMessage
from app.schema.models import DeepseekModelName

logger = logging.getLogger("FYZB_Service")

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("🚀 方圆智版服务总线启动中... 正在唤醒 AI 记忆库...")
    
    # 1. 启动短期与长期记忆
    async with get_agent_saver() as saver, get_agent_store() as store:
        # 2. 将它们挂载到全局状态 (app.state)，供所有对话路由提取
        app.state.saver = saver
        app.state.store = store
        logger.info("🧠 AI 记忆中枢已全线上线！")
        yield
        
    logger.info("🛑 正在关闭服务总线，断开记忆库...")

app = FastAPI(title="方圆智版 API", lifespan=lifespan)

# CORS 配置，允许前端 Next.js 跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = APIRouter()

# 🎯 强校验：接收 UserInput，返回 ChatMessage
@router.post("/chat", response_model=ChatMessage)
async def chat_with_ai(request: Request, user_input: UserInput):
    """
    与方圆智版大模型对话核心接口
    """
    # 💡 老师傅的伏笔：从全局状态中取出刚接通的记忆库！
    # （等咱们下一步接入 LangGraph 时，直接把这俩塞给 Agent，AI 就有记忆了）
    saver = request.app.state.saver
    store = request.app.state.store
    
    # 获取大模型引擎 (如果前端没指定，默认用 DeepSeek)
    model_name = user_input.model or DeepseekModelName.DEEPSEEK_CHAT
    llm = get_model(model_name)
    
    # 向大模型发问
    logger.info(f"收到用户提问: {user_input.message}")
    response = await llm.ainvoke(user_input.message)
    
    # 严格按照 Schema 合同，封装成标准格式返回给前端
    return ChatMessage(
        type="ai",
        content=response.content,
        # 暂时生成一个测试 run_id，后续接入 LangGraph 时会自动生成真实 ID
        run_id="fyzb-test-run-123" 
    )

@router.get("/courses")
async def get_courses():
    """保留给前端的课程接口"""
    return [
        {"id": 1, "title": "西装领口高级工艺", "price": "¥299"}
    ]

# 挂载路由
app.include_router(router, prefix="/api")