import logging
from typing import List
from langchain_core.tools import tool
from langchain_core.documents import Document
from langchain_postgres import PGVector
from langchain_community.embeddings import DashScopeEmbeddings
from core import settings

logger = logging.getLogger(__name__)

if settings.POSTGRES_PASSWORD is None:
    raise ValueError("POSTGRES_PASSWORD 未配置")
# 构造连接字符串 (psycopg 驱动)
CONNECTION_STRING = (
    f"postgresql+psycopg://{settings.POSTGRES_USER}:"
    f"{settings.POSTGRES_PASSWORD.get_secret_value()}@"
    f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/"
    f"{settings.POSTGRES_DB}"
)

@tool
def database_search(query: str) -> str:
    """
    搜索 AcmeTech 员工手册数据库。用于回答公司制度、流程和福利相关问题。
    """
    try:
        # 1. 初始化千问 Embedding (必须与入库一致)
        embeddings = DashScopeEmbeddings(
            model="text-embedding-v3",
            dashscope_api_key=settings.DASHSCOPE_API_KEY.get_secret_value()
        )

        # 2. 初始化向量数据库连接
        vector_store = PGVector(
            embeddings=embeddings,
            collection_name="employee_handbook",
            connection=CONNECTION_STRING,
            use_jsonb=True,
            # ==========================================
            # ✨ 核心改动点：适配 LlamaIndex 的表结构
            # ==========================================
            content_field="text",  # LlamaIndex 默认存内容的字段是 'text' 而非 'content'
        )

        # 3. 执行检索
        docs: List[Document] = vector_store.similarity_search(query, k=4)

        if not docs:
            return "未找到相关手册内容。"

        # 4. 格式化输出 (适配 LlamaIndex 的元数据格式)
        formatted_results = []
        for i, doc in enumerate(docs):
            # LlamaIndex 的元数据通常直接平铺在 metadata 字典中
            # Unstructured 提取的页码键值通常为 'page_label' 或 'page_number'
            page_num = doc.metadata.get("page_label") or doc.metadata.get("page_number", "未知")
            file_name = doc.metadata.get("file_name", "员工手册")
            
            content = doc.page_content.strip().replace("\n", " ")
            
            result_item = (
                f"--- 来源 [{i+1}] ({file_name} 第 {page_num} 页) ---\n"
                f"{content}"
            )
            formatted_results.append(result_item)

        return f"针对问题 '{query}'，我找到了以下参考信息：\n\n" + "\n\n".join(formatted_results)

    except Exception as e:
        logger.error(f"检索失败: {e}", exc_info=True)
        return f"查询出错: {str(e)}"