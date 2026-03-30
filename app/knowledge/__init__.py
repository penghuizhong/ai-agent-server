# app/knowledge/__init__.py
"""
RAG 知识库系统

基于 LlamaIndex 构建的向量知识库，支持:
- 文档索引
- 语义检索
- 上下文增强
"""

from app.knowledge.knowledge_base import KNOWLEDGE_BASE

__all__ = ["KNOWLEDGE_BASE"]
