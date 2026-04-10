import json
import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessageChunk, AIMessage

from agent.chatbot import chatbot
from memory.postgres import get_postgres_saver, get_postgres_store
from schema import UserInput, ChatMessage, StreamInput

logger = logging.getLogger("uvicorn")


# ── 启动/关闭 ────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("🚀 方圆智版启动中...")
    async with get_postgres_saver() as saver, get_postgres_store() as store:
        # 把记忆库挂载到 chatbot
        chatbot.checkpointer = saver
        chatbot.store = store
        logger.info("🧠 记忆库就绪")
        yield
    logger.info("🛑 服务关闭")


app = FastAPI(title="方圆智版 API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

router = APIRouter(prefix="/api")


# ── 健康检查 ─────────────────────────────────────────────────
@app.get("/health")
async def health_check():
    return {"status": "ok"}


# ── 一次性调用（非流式）──────────────────────────────────────
@router.post("/invoke", response_model=ChatMessage)
async def invoke(user_input: UserInput):
    """
    发送消息，等待完整回复后一次性返回。
    适合测试基本连通性。
    """
    thread_id = user_input.thread_id or str(uuid4())
    
    logger.info(f"POST的线程: thread_id={thread_id}")

    config = {"configurable": {"thread_id": thread_id}}
    input_data = {"messages": [HumanMessage(content=user_input.message)]}

    response = await chatbot.ainvoke(input_data, config=config)

    # 取最后一条 AI 消息
    ai_message = response["messages"][-1]
    content = ai_message.content if isinstance(ai_message.content, str) else str(ai_message.content)

    return ChatMessage(
        type="ai",
        content=content,
        run_id=str(uuid4()),
        thread_id=thread_id,
    )


# ── 流式调用 ─────────────────────────────────────────────────
@router.post("/stream")
async def stream(user_input: StreamInput):
    """
    流式返回，逐 token 推送给前端（SSE 格式）。
    """
    thread_id = user_input.thread_id or str(uuid4())
    config = {
        "configurable": {"thread_id": thread_id},
        "run_id": str(uuid4()),
    }
    input_data = {"messages": [HumanMessage(content=user_input.message)]}

    async def generate():
        try:
            async for stream_event in chatbot.astream(
                input_data,
                config=config,
                stream_mode=["messages", "updates"],
            ):
                stream_mode, event = stream_event

                # token 级别流式推送
                if stream_mode == "messages":
                    msg, metadata = event
                    if isinstance(msg, AIMessageChunk) and msg.content:
                        yield f"data: {json.dumps({'type': 'token', 'content': msg.content})}\n\n"

                # 完整消息推送（一轮结束时）
                if stream_mode == "updates":
                    for _, updates in event.items():
                        if not updates:
                            continue
                        for message in updates.get("messages", []):
                            if hasattr(message, "content"):
                                content = message.content if isinstance(message.content, str) else str(message.content)
                                yield f"data: {json.dumps({'type': 'message', 'content': content, 'thread_id': thread_id})}\n\n"

        except Exception as e:
            logger.error(f"流式生成出错: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': '服务内部错误'})}\n\n"
        finally:
            yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")



@router.get("/history/{thread_id}")
async def get_history(thread_id: str):
    try:
        config = {"configurable": {"thread_id": thread_id}}
        state = await chatbot.aget_state(config=config)
        hst = chatbot.aget_state_history(config=config)

        
        logger.info(f"获取CONFIG: CONFIG={config}")
        
        logger.info(f"state: {state}")
        
        logger.info(f"graph: {chatbot}")
        
        # 1. 安全获取消息
        messages = state.values.get("messages", []) if state.values else []
        
       
        
        formatted_messages = []
        for m in messages:
            # 3. 使用更标准的方法判断角色
            if isinstance(m, HumanMessage):
                role = "human"
            elif isinstance(m, AIMessage):
                role = "ai"
            else:
                role = "system" # 或者根据需要处理 ToolMessage
            
            # 4. 确保 content 是字符串（处理多模态情况）
            content = m.content
            if not isinstance(content, str):
                # 如果是多模态内容列表，这里需要根据业务逻辑提取文本
                content = str(content) 

            formatted_messages.append({
                "role": role,
                "content": content,
            })
            
        return {
            "thread_id": thread_id,
            "messages": formatted_messages,
        }
    except Exception as e:
        logger.error(f"获取历史出错 [thread_id={thread_id}]: {str(e)}", exc_info=True)
        return {"thread_id": thread_id, "messages": []}


app.include_router(router)