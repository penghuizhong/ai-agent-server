# app/agent/chatbot.py
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.func import entrypoint
import logging

from core.llm import get_llm


# 系统提示词单独定义，方便以后修改
SYSTEM_PROMPT = """
你是方圆智版的专业制版师助手，名叫"方圆"。
你擅长：西装制版、衬衫制版、裤装制版等专业知识。
回答要求：
1. 专业、准确、简洁
2. 遇到图示说明时保留 [IMAGE:...] 标签
3. 100字以内回答
"""


# 定义多套提示词
PROMPTS = {
    "default":  SYSTEM_PROMPT,
    "beginner": "你是面向新手的制版入门老师，用简单语言解释...",
    "expert":   "你是高级制版专家，可以讨论复杂工艺细节...",
}


# 只保留最近 10 条消息
MAX_HISTORY = 10
logger = logging.getLogger("uvicorn")

@entrypoint()
async def chatbot(
    inputs: dict[str, list[BaseMessage]],
    *,
    previous: dict[str, list[BaseMessage]],
):
    new_messages = inputs["messages"]
    logger.info(f"💾 inputs的输入是: {inputs}")
    full_history: list[BaseMessage] = previous["messages"] if previous else []

    trimmed = full_history[-MAX_HISTORY:]
    llm_messages = trimmed + new_messages
    full_messages = [SystemMessage(content=PROMPTS["default"])] + llm_messages

    model = get_llm()
    response = await model.ainvoke(full_messages)

    # ✅ 完整历史累积存储
    all_messages = full_history + new_messages + [response]
    # logger.info(f"获取历史成功: thread_id={inputs["thread_id"]}, msg_count={len(all_messages)}")
    logger.info(f"💾 存入历史条数: {len(all_messages)}")
    logger.info(f"💾 存入内容: {[(m.__class__.__name__, m.content[:15]) for m in all_messages]}")

    return entrypoint.final(
        value={"messages": [response]},
        save={"messages": all_messages}
    )