# app/agent/core.py
from langchain_core.messages import SystemMessage, HumanMessage
from fuzzywuzzy import process

from app.llm import LLMClient
from app.core.config import settings
from app.knowledge import KNOWLEDGE_BASE


class PatternAgent:
    """制版智能体核心"""
    
    def __init__(self):
        self.llm = LLMClient().get_model(streaming=True)
        self.server_url = settings.SERVER_URL

    def _retrieve_knowledge(self, query: str):
        """内部技能：行业知识检索"""
        best_match, score = process.extractOne(query, KNOWLEDGE_BASE.keys())
        return KNOWLEDGE_BASE[best_match] if score > 60 else ""

    async def run(self, query: str):
        """执行 Agent 思考逻辑"""
        knowledge = self._retrieve_knowledge(query)
        
        system_prompt = (
            f"你是资深制版师方圆。请结合专业知识回答：{knowledge}\n"
            f"⚠️ 规则：1. 必须原样保留 [IMAGE:...] 标签。2. 100字内。"
        )

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=query)
        ]

        async for chunk in self.llm.astream(messages):
            content = chunk.content
            if content:
                if "[IMAGE:" in content:
                    content = content.replace("[IMAGE:", f"\n📸 参考图示：\n{self.server_url}/").replace("]", "")
                yield content
