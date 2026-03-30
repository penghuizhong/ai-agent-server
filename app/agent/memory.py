# app/agent/memory.py
"""
Agent 记忆管理
负责短期记忆（会话上下文）和长期记忆（知识库）
"""


class AgentMemory:
    """Agent 记忆管理器"""
    
    def __init__(self):
        self.short_term = {}  # 会话级记忆
        self.long_term = {}   # 持久化记忆
    
    def add_to_short_term(self, session_id: str, message: dict):
        """添加短期记忆"""
        if session_id not in self.short_term:
            self.short_term[session_id] = []
        self.short_term[session_id].append(message)
    
    def get_short_term(self, session_id: str, limit: int = 10) -> list:
        """获取短期记忆"""
        return self.short_term.get(session_id, [])[-limit:]
    
    def clear_short_term(self, session_id: str):
        """清空短期记忆"""
        self.short_term.pop(session_id, None)
