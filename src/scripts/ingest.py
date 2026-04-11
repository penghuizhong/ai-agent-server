import os
import asyncio
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex, Settings
from llama_index.core.readers.base import BaseReader
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.readers.file import UnstructuredReader

# ─── ✨ 核心改动：彻底移除对 core.config 的依赖，改为直读 .env ───
load_dotenv()

async def ingest_with_llama_index(file_dir: str):
    """
    使用 LlamaIndex 进行高精度入库 (纯净解耦版)
    """
    
    # 从系统环境或 .env 直接获取配置
    dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
    embedding_model = os.getenv("EMBEDDING_MODEL_NAME", "text-embedding-v3")
    
    pg_host = os.getenv("POSTGRES_HOST", "postgres")
    pg_port = os.getenv("POSTGRES_PORT", "5432")
    pg_db = os.getenv("POSTGRES_DB", "fyzb")
    pg_user = os.getenv("POSTGRES_USER", "postgres")
    pg_password = os.getenv("POSTGRES_PASSWORD")
    table_prefix = os.getenv("TABLE_NAME_PREFIX", "agent_server_")

    # 1. 初始化千问 Embedding (DashScope)
    if not dashscope_api_key or not embedding_model:
        raise ValueError("DASHSCOPE_API_KEY 或 EMBEDDING_MODEL_NAME 未配置")
    
    # 注意：直接使用 dashscope_api_key，去掉了原先的 .get_secret_value()
    embed_model = DashScopeEmbedding(
        model_name=embedding_model,
        api_key=dashscope_api_key
    )
    # 设置 LlamaIndex 全局嵌入模型
    Settings.embed_model = embed_model

    # 2. 配置 Unstructured 解析器
    unstructured_reader = UnstructuredReader()
    
    # 3. 定义支持的所有后缀名，统一交给 Unstructured 处理
    supported_extensions = [".pdf", ".docx", ".doc", ".md", ".txt", ".html"]
    extension_mapping: dict[str, BaseReader] = {
        ext: unstructured_reader for ext in supported_extensions
    }

    # 4. 动态加载文档
    reader = SimpleDirectoryReader(
        input_dir=file_dir,
        recursive=True,
        file_extractor=extension_mapping
    )

    print(f"正在从目录加载文档: {file_dir}...")
    documents = reader.load_data()

    # 5. 初始化 Postgres 向量存储适配器
    if not pg_password:
        raise ValueError("POSTGRES_PASSWORD 未配置")

    vector_store = PGVectorStore.from_params(
        host=pg_host,
        port=pg_port,
        database=pg_db,
        user=pg_user,
        password=pg_password,  # 取消了 .get_secret_value()
        table_name=table_prefix,
        embed_dim=1024  # text-embedding-v3 的输出维度
    )

    # 6. 构建索引并入库
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    print("正在进行向量化并写入数据库...")
    VectorStoreIndex.from_documents(
        documents, 
        storage_context=storage_context,
        show_progress=True
    )
    
    print(f"成功入库！已处理 {len(documents)} 个原始文档对象。")