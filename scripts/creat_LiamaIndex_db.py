import os
from dotenv import load_dotenv
# 引入 LlamaIndex 的核心组件
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext, load_index_from_storage

# 加载环境变量 (确保 .env 里有 OPENAI_API_KEY)
load_dotenv()

def build_and_save_index(data_folder="./data", persist_folder="./llama_storage"):
    """
    第一步：吸收您的《方圆智版》教材并保存
    """
    print(f"正在读取 {data_folder} 目录下的所有打版文档...")
    
    # 🎯 惊艳点 1：SimpleDirectoryReader 自动通吃 PDF、Word、TXT，根本不用写 if-else 判断！
    documents = SimpleDirectoryReader(data_folder).load_data()
    
    # 🎯 惊艳点 2：一行代码搞定切块 (Chunking) 和 向量化 (Embedding)
    index = VectorStoreIndex.from_documents(documents)
    
    # 将学习好的大脑保存到硬盘，下次不用重新学
    index.storage_context.persist(persist_dir=persist_folder)
    print(f"知识库已建立并保存在 {persist_folder}！")
    
    return index

def query_knowledge_base(query_text, persist_folder="./llama_storage"):
    """
    第二步：客户提问时，直接从硬盘唤醒大脑并回答
    """
    # 从硬盘加载刚才存好的知识
    storage_context = StorageContext.from_defaults(persist_dir=persist_folder)
    index = load_index_from_storage(storage_context)
    
    # 🎯 惊艳点 3：直接生成一个问答引擎，返回结果自带完整上下文
    query_engine = index.as_query_engine(similarity_top_k=3)
    response = query_engine.query(query_text)
    
    return response

if __name__ == "__main__":
    # 1. 假设您把《西装领口工艺.pdf》放在了 data 文件夹里
    # build_and_save_index() # 第一次运行，或者有新课程发布时调用
    
    # 2. 模拟前台用户的提问
    question = "领口不服帖，缩水率应该怎么预留？"
    answer = query_knowledge_base(question)
    
    print(f"\n🙋 客户提问: {question}")
    print(f"\n🤖 智版回答: {answer.response}")
    
    # LlamaIndex 还能直接告诉您，这句话是参考了哪篇文档的哪一页！
    print(f"\n📚 引用的打版教材:")
    for node in answer.source_nodes:
        print(f" - 文件: {node.metadata.get('file_name')}")