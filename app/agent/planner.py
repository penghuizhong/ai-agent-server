# app/agent/planner.py
"""
Agent 任务规划器
负责将用户请求拆解为可执行的任务序列
"""


class TaskPlanner:
    """任务规划器"""
    
    def plan(self, query: str) -> list[dict]:
        """
        将用户查询拆解为任务列表
        
        Args:
            query: 用户输入
            
        Returns:
            任务列表，每个任务包含 type 和 params
        """
        # TODO: 实现任务拆解逻辑
        return [{"type": "chat", "params": {"query": query}}]
