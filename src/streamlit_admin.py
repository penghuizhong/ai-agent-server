import streamlit as st
import asyncio
import os
import shutil
from datetime import datetime
from scripts.ingest import ingest_with_llama_index  # 导入您封装好的入库函数
from core import settings # 确保路径正确
import psycopg
from psycopg import sql

# 页面配置
st.set_page_config(
    page_title="方圆智版 - 知识库管理后台",
    page_icon="🤖",
    layout="wide"
)

# --- 数据库状态检查函数 ---
def get_db_stats():
    """获取当前向量表中的记录总数"""
    try:
        conn_str = f"host={settings.POSTGRES_HOST} port={settings.POSTGRES_PORT} dbname={settings.POSTGRES_DB} user={settings.POSTGRES_USER} password={settings.POSTGRES_PASSWORD.get_secret_value()}"
        with psycopg.connect(conn_str) as conn:
            with conn.cursor() as cur:
                # ✨ 核心改动：使用 sql.SQL 和 sql.Identifier 安全地处理表名
                table_name = f"data_{settings.TABLE_NAME_PREFIX}"
                query = sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(table_name))
                
                cur.execute(query)
                result = cur.fetchone()
                if result:
                    count = result[0]
                    return count
                else:
                    return 0  # 或者返回一个默认值
                
    except Exception as e:
        print(f"DB Stats Error: {e}")
        return "未知"

# --- 侧边栏：系统状态 ---
with st.sidebar:
    st.header("⚙️ 系统状态")
    st.info(f"当前环境: {'Docker' if os.path.exists('/.dockerenv') else '宿主机 (Mac M5 Pro)'}")
    st.write(f"目标数据库: `{settings.POSTGRES_DB}`")
    st.write(f"目标表前缀: `{settings.TABLE_NAME_PREFIX}`")
    
    if st.button("刷新统计数据"):
        st.rerun()
    
    node_count = get_db_stats()
    st.metric("已存入向量节点数", node_count)

# --- 主界面 ---
st.title("🛡️ 方圆智版知识库管理")
st.markdown("---")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📤 上传新文档")
    uploaded_files = st.file_uploader(
        "将版型手册或员工规章拖入此处", 
        type=["pdf", "md", "docx", "txt"], 
        accept_multiple_files=True
    )
    
    temp_dir = "./data/uploads" # 统一存放上传文件的目录
    
    if st.button("🚀 开始处理并入库", type="primary"):
        if not uploaded_files:
            st.warning("请先上传文件。")
        else:
            try:
                # 1. 清理并准备临时目录
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
                os.makedirs(temp_dir, exist_ok=True)
                
                # 2. 保存上传的文件到磁盘
                for uploaded_file in uploaded_files:
                    file_path = os.path.join(temp_dir, uploaded_file.name)
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                
                st.info(f"已暂存 {len(uploaded_files)} 个文件，准备开始向量化...")
                
                # 3. 驱动异步入库逻辑
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("正在启动 LlamaIndex 引擎...")
                # 创建新的事件循环以避免与 Streamlit 冲突
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(ingest_with_llama_index(temp_dir))
                
                progress_bar.progress(100)
                st.success(f"🎉 成功！{len(uploaded_files)} 个文档已完成解析并存入 Postgres。")
                
            except Exception as e:
                st.error(f"❌ 入库过程中发生错误: {str(e)}")
            finally:
                # 任务完成后可以根据需要决定是否清理 temp_dir
                pass

with col2:
    st.subheader("📜 运行说明")
    st.write("""
    1. **文件解析**：系统会自动调用 **Unstructured** 引擎，高精度识别 PDF 中的表格。
    2. **向量对齐**：使用 **阿里千问 (DashScope)** 的 `text-embedding-v3` 模型进行特征提取。
    3. **存储位置**：数据将持久化在 PostgreSQL 的向量插件中，供 **LangGraph** 检索工具调用。
    """)
    
    st.warning("💡 **注意**：大文件解析较慢（尤其是 PDF 表格），请观察控制台输出或等待前端反馈。")

# --- 底部日志区 ---
st.markdown("---")
st.caption(f"方圆智版管理后台 v1.0 | 最后操作时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")