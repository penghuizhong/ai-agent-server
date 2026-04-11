import asyncio
from llama_index.core import SimpleDirectoryReader, StorageContext, VectorStoreIndex, Settings
from llama_index.core.readers.base import BaseReader
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.readers.file import UnstructuredReader
from core import settings


async def ingest_with_llama_index(file_dir: str):
    """
    使用 LlamaIndex 进行高精度入库
    """
    
   
    # 1. 初始化千问 Embedding (DashScope)
    # 确保坐标系与 tools.py 中的一致
    if settings.DASHSCOPE_API_KEY is None or settings.EMBEDDING_MODEL_NAME is None:
        raise ValueError("DASHSCOPE_API_KEY 或 EMBEDDING_MODEL_NAME 未配置")
    
    # 这里直接使用 LlamaIndex 提供的 DashScopeEmbedding 适配器适配千问embeddings，无需手动调用 DashScopeEmbeddings 类
    embed_model = DashScopeEmbedding(
        model_name=settings.EMBEDDING_MODEL_NAME,
        api_key=settings.DASHSCOPE_API_KEY.get_secret_value()
    )
    # 设置 LlamaIndex 全局嵌入模型
    Settings.embed_model = embed_model

    # 2. 配置 Unstructured 解析器
    # 这一步替代了 LlamaParse，使用本地的 Unstructured 引擎
    unstructured_reader = UnstructuredReader()
    
     # 显式指定字典的值类型为 BaseReader
    extension_mapping: dict[str, BaseReader] = {
    ".pdf": unstructured_reader,
    ".docx": unstructured_reader,
    ".doc": unstructured_reader
    }
    

   # 定义支持的所有后缀名，统一交给 Unstructured 处理
    supported_extensions = [".pdf", ".docx", ".doc", ".md", ".txt", ".html"]
    extension_mapping = {ext: unstructured_reader for ext in supported_extensions}

    # 3. 动态加载
    reader = SimpleDirectoryReader(
    input_dir=file_dir,
    recursive=True,
    file_extractor=extension_mapping  # 传入映射字典
    )

    print(f"正在从目录加载文档: {file_dir}...")
    # load_data 会自动完成读取、解析并转化为 LlamaIndex 的 Document 对象
    documents = reader.load_data()

    # 4. 初始化 Postgres 向量存储适配器
    # 对应您 pyproject.toml 中的 llama-index-vector-stores-postgres
    
    if settings.POSTGRES_PASSWORD is None:
        raise ValueError("POSTGRES_PASSWORD 未配置")

    vector_store = PGVectorStore.from_params(
        host=settings.POSTGRES_HOST,
        port=str(settings.POSTGRES_PORT) if settings.POSTGRES_PORT else "5432",
        database=settings.POSTGRES_DB,
        user=settings.POSTGRES_USER,
        password=settings.POSTGRES_PASSWORD.get_secret_value(),
        table_name=settings.TABLE_NAME_PREFIX, # 存储表名
        embed_dim=1536  # text-embedding-v3 的输出维度
    )

    # 5. 构建索引并入库
    # 这里会自动完成：切片 (Chunking) -> 向量化 (Embedding) -> 写入 (Insert)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)
    
    print("正在进行向量化并写入数据库...")
    VectorStoreIndex.from_documents(
        documents, 
        storage_context=storage_context,
        show_progress=True
    )
    
    print(f"成功入库！已处理 {len(documents)} 个原始文档对象。")
