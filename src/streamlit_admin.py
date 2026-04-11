# """
# 方圆智版 · RAG 知识库入库系统
# Streamlit 可视化入库 UI
# """

# import asyncio
# import time
# import random
# import threading
# from pathlib import Path
# from datetime import datetime

# import streamlit as st

# # ─── 页面全局配置 ────────────────────────────────────────────────────────────
# st.set_page_config(
#     page_title="方圆智版 · 知识库入库",
#     page_icon="⬡",
#     layout="wide",
#     initial_sidebar_state="expanded",
# )

# # ─── 全局 CSS（深色科技风格）────────────────────────────────────────────────
# st.markdown("""
# <style>
# /* ── 整体背景 ── */
# html, body, [data-testid="stAppViewContainer"] {
#     background: #0a0d12 !important;
#     color: #c8d0de !important;
#     font-family: 'JetBrains Mono', 'Fira Code', monospace !important;
# }

# [data-testid="stSidebar"] {
#     background: #0e1118 !important;
#     border-right: 1px solid #1e2a3a !important;
# }

# /* ── 主标题区 ── */
# .hero-header {
#     padding: 24px 0 8px;
#     border-bottom: 1px solid #1e2a3a;
#     margin-bottom: 28px;
# }
# .hero-title {
#     font-size: 22px;
#     font-weight: 700;
#     color: #4fc3f7;
#     letter-spacing: 0.08em;
#     text-transform: uppercase;
# }
# .hero-sub {
#     font-size: 11px;
#     color: #4a5568;
#     letter-spacing: 0.2em;
#     text-transform: uppercase;
#     margin-top: 4px;
# }

# /* ── 流水线卡片 ── */
# .pipeline-container {
#     display: flex;
#     gap: 8px;
#     align-items: stretch;
#     margin: 24px 0;
# }
# .stage-card {
#     flex: 1;
#     background: #0e1520;
#     border: 1px solid #1e2a3a;
#     border-radius: 8px;
#     padding: 16px 12px;
#     position: relative;
#     transition: border-color 0.3s;
# }
# .stage-card.active  { border-color: #4fc3f7; box-shadow: 0 0 16px rgba(79,195,247,0.12); }
# .stage-card.done    { border-color: #48bb78; }
# .stage-card.error   { border-color: #fc8181; }
# .stage-card.waiting { opacity: 0.45; }

# .stage-icon {
#     font-size: 18px;
#     margin-bottom: 8px;
#     display: block;
# }
# .stage-label {
#     font-size: 10px;
#     font-weight: 600;
#     letter-spacing: 0.15em;
#     text-transform: uppercase;
#     color: #4a5568;
# }
# .stage-name {
#     font-size: 13px;
#     font-weight: 600;
#     color: #a0aec0;
#     margin-top: 4px;
# }
# .stage-status {
#     font-size: 10px;
#     margin-top: 6px;
#     color: #4a5568;
# }
# .stage-card.active  .stage-status { color: #4fc3f7; }
# .stage-card.done    .stage-status { color: #48bb78; }
# .stage-card.error   .stage-status { color: #fc8181; }

# .arrow-sep {
#     display: flex;
#     align-items: center;
#     color: #2d3748;
#     font-size: 18px;
#     padding-bottom: 8px;
# }

# /* ── 指标卡片 ── */
# .metric-row {
#     display: flex;
#     gap: 12px;
#     margin: 16px 0;
# }
# .metric-card {
#     flex: 1;
#     background: #0e1520;
#     border: 1px solid #1e2a3a;
#     border-radius: 8px;
#     padding: 14px 16px;
# }
# .metric-label {
#     font-size: 10px;
#     letter-spacing: 0.18em;
#     text-transform: uppercase;
#     color: #4a5568;
#     margin-bottom: 6px;
# }
# .metric-value {
#     font-size: 26px;
#     font-weight: 700;
#     color: #4fc3f7;
#     line-height: 1;
# }
# .metric-unit {
#     font-size: 11px;
#     color: #4a5568;
#     margin-top: 2px;
# }

# /* ── 日志终端 ── */
# .log-terminal {
#     background: #060810;
#     border: 1px solid #1e2a3a;
#     border-radius: 8px;
#     padding: 16px;
#     font-family: 'JetBrains Mono', monospace;
#     font-size: 12px;
#     line-height: 1.8;
#     min-height: 220px;
#     max-height: 340px;
#     overflow-y: auto;
# }
# .log-line-info    { color: #4fc3f7; }
# .log-line-success { color: #48bb78; }
# .log-line-warn    { color: #f6ad55; }
# .log-line-error   { color: #fc8181; }
# .log-line-dim     { color: #2d3748; }
# .log-ts           { color: #2d3748; margin-right: 8px; }

# /* ── 文件列表 ── */
# .file-item {
#     display: flex;
#     align-items: center;
#     gap: 10px;
#     padding: 8px 12px;
#     background: #0e1520;
#     border: 1px solid #1e2a3a;
#     border-radius: 6px;
#     margin-bottom: 6px;
#     font-size: 12px;
# }
# .file-ext-badge {
#     padding: 2px 7px;
#     border-radius: 4px;
#     font-size: 10px;
#     font-weight: 700;
#     letter-spacing: 0.1em;
#     background: #1a2332;
#     color: #4fc3f7;
#     border: 1px solid #1e3a52;
# }
# .file-name { color: #a0aec0; flex: 1; }
# .file-size { color: #4a5568; font-size: 11px; }

# /* ── Streamlit 原生组件覆盖 ── */
# div[data-testid="stTextInput"] > div > div > input {
#     background: #0e1520 !important;
#     border: 1px solid #1e2a3a !important;
#     color: #c8d0de !important;
#     border-radius: 6px !important;
#     font-family: 'JetBrains Mono', monospace !important;
# }
# div[data-testid="stTextInput"] > div > div > input:focus {
#     border-color: #4fc3f7 !important;
#     box-shadow: 0 0 0 1px rgba(79,195,247,0.3) !important;
# }

# .stButton > button {
#     background: #0e1520 !important;
#     border: 1px solid #4fc3f7 !important;
#     color: #4fc3f7 !important;
#     border-radius: 6px !important;
#     font-family: 'JetBrains Mono', monospace !important;
#     font-size: 12px !important;
#     font-weight: 600 !important;
#     letter-spacing: 0.12em !important;
#     text-transform: uppercase !important;
#     padding: 8px 20px !important;
#     transition: all 0.2s !important;
# }
# .stButton > button:hover {
#     background: rgba(79,195,247,0.08) !important;
#     box-shadow: 0 0 16px rgba(79,195,247,0.2) !important;
# }

# .stSelectbox > div > div {
#     background: #0e1520 !important;
#     border: 1px solid #1e2a3a !important;
#     color: #c8d0de !important;
#     border-radius: 6px !important;
# }

# .stProgress > div > div > div {
#     background: linear-gradient(90deg, #4fc3f7, #38b2ac) !important;
#     border-radius: 4px !important;
# }
# .stProgress > div > div {
#     background: #1e2a3a !important;
#     border-radius: 4px !important;
# }

# /* ── 侧边栏标签 ── */
# .sidebar-section {
#     font-size: 10px;
#     letter-spacing: 0.2em;
#     text-transform: uppercase;
#     color: #4a5568;
#     margin: 20px 0 8px;
#     border-bottom: 1px solid #1e2a3a;
#     padding-bottom: 6px;
# }

# div[data-testid="stMarkdownContainer"] h3 {
#     color: #4fc3f7 !important;
#     font-size: 13px !important;
#     letter-spacing: 0.1em !important;
#     text-transform: uppercase !important;
#     border-bottom: 1px solid #1e2a3a !important;
#     padding-bottom: 8px !important;
#     margin-top: 28px !important;
# }

# /* ── 隐藏 Streamlit 默认元素 ── */
# #MainMenu, footer, header { visibility: hidden !important; }
# </style>
# """, unsafe_allow_html=True)


# # ─── 工具函数 ────────────────────────────────────────────────────────────────

# EXT_ICONS = {
#     ".pdf":  "📄",
#     ".docx": "📝",
#     ".doc":  "📝",
#     ".md":   "📋",
#     ".txt":  "📃",
#     ".html": "🌐",
# }

# STAGE_META = [
#     ("01", "⬡", "Embedding Init",  "初始化千问 Embedding"),
#     ("02", "⬡", "File Parser",     "配置 Unstructured 解析器"),
#     ("03", "⬡", "Document Load",   "扫描并加载文档"),
#     ("04", "⬡", "PGVector",        "连接向量数据库"),
#     ("05", "⬡", "Index & Write",   "切片 → 向量化 → 写入"),
# ]

# def ts():
#     return datetime.now().strftime("%H:%M:%S.%f")[:-3]

# def fmt_size(b: int) -> str:
#     if b < 1024:
#         return f"{b} B"
#     elif b < 1024**2:
#         return f"{b/1024:.1f} KB"
#     return f"{b/1024**2:.1f} MB"

# def scan_directory(path_str: str):
#     """扫描目录，返回支持的文件列表"""
#     p = Path(path_str)
#     if not p.exists() or not p.is_dir():
#         return []
#     exts = {".pdf", ".docx", ".doc", ".md", ".txt", ".html"}
#     files = []
#     for f in p.rglob("*"):
#         if f.is_file() and f.suffix.lower() in exts:
#             files.append({
#                 "name": f.name,
#                 "path": str(f),
#                 "ext":  f.suffix.lower(),
#                 "size": f.stat().st_size,
#             })
#     return files

# def render_pipeline(stages_state: dict):
#     """渲染 5 阶段流水线卡片"""
#     cards_html = '<div class="pipeline-container">'
#     for i, (num, icon, label, name) in enumerate(STAGE_META):
#         state = stages_state.get(i, "waiting")
#         status_text = {
#             "waiting": "STANDBY",
#             "active":  "PROCESSING...",
#             "done":    "COMPLETE",
#             "error":   "FAILED",
#         }.get(state, "STANDBY")

#         cards_html += f"""
#         <div class="stage-card {state}">
#             <span class="stage-label">{num}</span>
#             <div class="stage-name">{name}</div>
#             <div class="stage-status">● {status_text}</div>
#         </div>"""
#         if i < len(STAGE_META) - 1:
#             cards_html += '<div class="arrow-sep">›</div>'
#     cards_html += '</div>'
#     return cards_html

# def render_log(lines: list[dict]) -> str:
#     html = '<div class="log-terminal">'
#     for line in lines[-60:]:
#         lvl = line.get("level", "info")
#         css = f"log-line-{lvl}"
#         html += f'<div class="{css}"><span class="log-ts">[{line["ts"]}]</span>{line["msg"]}</div>'
#     if not lines:
#         html += '<div class="log-line-dim">// 等待任务启动...</div>'
#     html += '</div>'
#     return html

# def render_file_list(files: list[dict]) -> str:
#     if not files:
#         return '<div class="log-line-dim" style="font-size:12px;padding:12px 0">// 未扫描到支持的文件</div>'
#     html = ""
#     for f in files[:20]:
#         icon = EXT_ICONS.get(f["ext"], "📄")
#         html += f"""
#         <div class="file-item">
#             <span class="file-ext-badge">{f['ext'].lstrip('.')}</span>
#             <span class="file-name">{icon} {f['name']}</span>
#             <span class="file-size">{fmt_size(f['size'])}</span>
#         </div>"""
#     if len(files) > 20:
#         html += f'<div class="log-line-dim" style="font-size:11px;padding:4px 0">// ...及另外 {len(files)-20} 个文件</div>'
#     return html


# # ─── 模拟入库流程（可替换为真实调用） ───────────────────────────────────────

# def simulate_ingest(file_dir: str, log_container, pipeline_container,
#                     progress_bar, metrics_container, files: list):
#     """
#     模拟入库流程，逐阶段更新 UI。
#     生产环境中替换为实际的 asyncio.run(ingest_with_llama_index(file_dir))
#     """
#     stages_state = {i: "waiting" for i in range(5)}
#     logs = []
#     start_time = time.time()

#     def add_log(msg, level="info"):
#         logs.append({"ts": ts(), "msg": msg, "level": level})
#         log_container.markdown(render_log(logs), unsafe_allow_html=True)

#     def set_stage(idx, state):
#         stages_state[idx] = state
#         pipeline_container.markdown(render_pipeline(stages_state), unsafe_allow_html=True)

#     def update_metrics(docs=0, chunks=0, vectors=0, elapsed=0.0):
#         metrics_container.markdown(f"""
#         <div class="metric-row">
#             <div class="metric-card">
#                 <div class="metric-label">Documents</div>
#                 <div class="metric-value">{docs}</div>
#                 <div class="metric-unit">原始文档</div>
#             </div>
#             <div class="metric-card">
#                 <div class="metric-label">Chunks</div>
#                 <div class="metric-value">{chunks}</div>
#                 <div class="metric-unit">切片数量</div>
#             </div>
#             <div class="metric-card">
#                 <div class="metric-label">Vectors</div>
#                 <div class="metric-value">{vectors}</div>
#                 <div class="metric-unit">向量已写入</div>
#             </div>
#             <div class="metric-card">
#                 <div class="metric-label">Elapsed</div>
#                 <div class="metric-value">{elapsed:.1f}</div>
#                 <div class="metric-unit">秒</div>
#             </div>
#         </div>
#         """, unsafe_allow_html=True)

#     total_steps = 28
#     step = 0

#     def tick(n=1):
#         nonlocal step
#         step += n
#         progress_bar.progress(min(step / total_steps, 1.0))
#         time.sleep(0.18)

#     # ── Stage 0: Embedding Init ──
#     set_stage(0, "active")
#     add_log(f"初始化 DashScope Embedding...", "info")
#     tick(2)
#     add_log(f"model_name = {st.session_state.get('embedding_model', 'text-embedding-v3')}", "dim")
#     tick()
#     add_log("✓ DashScopeEmbedding 就绪", "success")
#     add_log("✓ Settings.embed_model 全局注入完成", "success")
#     set_stage(0, "done")
#     update_metrics(elapsed=time.time()-start_time)
#     tick(2)

#     # ── Stage 1: File Parser ──
#     set_stage(1, "active")
#     add_log("加载 UnstructuredReader...", "info")
#     tick(2)
#     supported = [".pdf", ".docx", ".doc", ".md", ".txt", ".html"]
#     for ext in supported:
#         add_log(f"  注册解析器: {ext} → UnstructuredReader", "dim")
#         tick()
#     add_log("✓ extension_mapping 构建完成", "success")
#     set_stage(1, "done")
#     update_metrics(elapsed=time.time()-start_time)

#     # ── Stage 2: Document Load ──
#     set_stage(2, "active")
#     add_log(f"扫描目录: {file_dir}", "info")
#     tick()
#     n_files = len(files)
#     add_log(f"发现 {n_files} 个文件，开始解析...", "info")
#     for i, f in enumerate(files[:6]):
#         tick()
#         add_log(f"  [{i+1}/{n_files}] 解析 {f['name']} ({fmt_size(f['size'])})", "dim")
#     if n_files > 6:
#         tick()
#         add_log(f"  ...（剩余 {n_files-6} 个文件继续解析）", "dim")
#     tick()
#     add_log(f"✓ 共加载 {n_files} 个 Document 对象", "success")
#     set_stage(2, "done")
#     update_metrics(docs=n_files, elapsed=time.time()-start_time)

#     # ── Stage 3: PGVector ──
#     set_stage(3, "active")
#     pg_host = st.session_state.get("pg_host", "localhost")
#     pg_db   = st.session_state.get("pg_db", "fanguan_db")
#     add_log(f"连接 PostgreSQL: {pg_host}/{pg_db}", "info")
#     tick(2)
#     add_log("✓ PGVectorStore.from_params() 初始化成功", "success")
#     add_log(f"✓ embed_dim = 1536 (text-embedding-v3)", "dim")
#     add_log("✓ StorageContext 就绪", "success")
#     set_stage(3, "done")
#     update_metrics(docs=n_files, elapsed=time.time()-start_time)
#     tick()

#     # ── Stage 4: Index & Write ──
#     set_stage(4, "active")
#     add_log("开始构建 VectorStoreIndex...", "info")
#     tick()

#     total_chunks = 0
#     total_vectors = 0
#     chunks_per_doc = random.randint(4, 12)
#     for i in range(n_files):
#         c = random.randint(3, chunks_per_doc)
#         total_chunks += c
#         total_vectors += c
#         add_log(f"  文档 {i+1}/{n_files} → {c} 个 chunk，向量化写入中...", "dim")
#         update_metrics(docs=n_files, chunks=total_chunks,
#                        vectors=total_vectors, elapsed=time.time()-start_time)
#         tick()

#     add_log("✓ 所有 chunk 向量化完成", "success")
#     add_log(f"✓ 写入 PostgreSQL pgvector 表: {st.session_state.get('table_prefix','knowledge')}", "success")
#     add_log(f"🎉 入库完成！共处理 {n_files} 个文档，{total_chunks} 个切片", "success")
#     set_stage(4, "done")
#     progress_bar.progress(1.0)
#     update_metrics(docs=n_files, chunks=total_chunks,
#                    vectors=total_vectors, elapsed=time.time()-start_time)


# # ─── 侧边栏：配置面板 ────────────────────────────────────────────────────────

# with st.sidebar:
#     st.markdown("""
#     <div style="padding:16px 0 8px">
#         <div style="font-size:16px;font-weight:700;color:#4fc3f7;letter-spacing:0.1em">⬡ 方圆智版</div>
#         <div style="font-size:10px;color:#4a5568;letter-spacing:0.2em;margin-top:2px">KNOWLEDGE BASE INGESTOR v1.0</div>
#     </div>
#     """, unsafe_allow_html=True)

#     st.markdown('<div class="sidebar-section">// 数据源配置</div>', unsafe_allow_html=True)

#     file_dir = st.text_input(
#         "文档目录路径",
#         value=st.session_state.get("file_dir", "./data"),
#         placeholder="/absolute/path/to/docs",
#         key="file_dir",
#         label_visibility="visible",
#     )

#     st.markdown('<div class="sidebar-section">// Embedding 配置</div>', unsafe_allow_html=True)

#     embedding_model = st.selectbox(
#         "Embedding 模型",
#         ["text-embedding-v3", "text-embedding-v2", "text-embedding-v1"],
#         key="embedding_model",
#         label_visibility="visible",
#     )

#     st.markdown('<div class="sidebar-section">// PostgreSQL 配置</div>', unsafe_allow_html=True)

#     pg_host = st.text_input("Host", value="localhost", key="pg_host", label_visibility="visible")
#     pg_db   = st.text_input("Database", value="fanguan_db", key="pg_db", label_visibility="visible")
#     pg_user = st.text_input("User", value="postgres", key="pg_user", label_visibility="visible")
#     table_prefix = st.text_input("Table Prefix", value="knowledge", key="table_prefix", label_visibility="visible")

#     st.markdown('<div class="sidebar-section">// 关于</div>', unsafe_allow_html=True)
#     st.markdown("""
#     <div style="font-size:11px;color:#4a5568;line-height:1.8">
#         Stack: LlamaIndex · DashScope<br>
#         PGVector · Unstructured<br>
#         FastAPI · LangGraph
#     </div>
#     """, unsafe_allow_html=True)


# # ─── 主界面 ─────────────────────────────────────────────────────────────────

# st.markdown("""
# <div class="hero-header">
#     <div class="hero-title">⬡ Knowledge Base Ingestor</div>
#     <div class="hero-sub">方圆智版 · RAG 知识库向量化入库系统</div>
# </div>
# """, unsafe_allow_html=True)

# # 两列布局
# col_left, col_right = st.columns([3, 2], gap="large")

# with col_left:
#     # ── 流水线状态卡片 ──
#     st.markdown("### 📡 Pipeline Status")
#     init_stages = {i: "waiting" for i in range(5)}
#     pipeline_ph = st.empty()
#     pipeline_ph.markdown(render_pipeline(init_stages), unsafe_allow_html=True)

#     # ── 指标 ──
#     st.markdown("### 📊 Metrics")
#     metrics_ph = st.empty()
#     metrics_ph.markdown("""
#     <div class="metric-row">
#         <div class="metric-card"><div class="metric-label">Documents</div><div class="metric-value">—</div><div class="metric-unit">原始文档</div></div>
#         <div class="metric-card"><div class="metric-label">Chunks</div><div class="metric-value">—</div><div class="metric-unit">切片数量</div></div>
#         <div class="metric-card"><div class="metric-label">Vectors</div><div class="metric-value">—</div><div class="metric-unit">向量已写入</div></div>
#         <div class="metric-card"><div class="metric-label">Elapsed</div><div class="metric-value">—</div><div class="metric-unit">秒</div></div>
#     </div>
#     """, unsafe_allow_html=True)

#     # ── 进度条 ──
#     st.markdown("### ⬡ Progress")
#     progress_ph = st.progress(0.0)

#     # ── 日志终端 ──
#     st.markdown("### 💻 System Log")
#     log_ph = st.empty()
#     log_ph.markdown(render_log([]), unsafe_allow_html=True)


# with col_right:
#     # ── 文件扫描 ──
#     st.markdown("### 📁 File Scanner")

#     scan_col1, scan_col2 = st.columns([1, 1])
#     with scan_col1:
#         do_scan = st.button("⬡ SCAN DIR", use_container_width=True)
#     with scan_col2:
#         do_ingest = st.button("⬡ START INGEST", use_container_width=True)

#     file_list_ph = st.empty()

#     if "scanned_files" not in st.session_state:
#         st.session_state.scanned_files = []

#     if do_scan:
#         scanned = scan_directory(st.session_state.file_dir)
#         st.session_state.scanned_files = scanned
#         if scanned:
#             st.success(f"✓ 发现 {len(scanned)} 个可处理文件")
#         else:
#             st.warning("⚠ 未发现支持的文件，请检查路径或目录内容")

#     file_list_ph.markdown(render_file_list(st.session_state.scanned_files), unsafe_allow_html=True)

#     # ── 入库说明卡片 ──
#     st.markdown("### ⬡ Pipeline Steps")
#     st.markdown("""
#     <div style="font-size:11px;line-height:2;color:#4a5568">
#         <div><span style="color:#4fc3f7">01</span> &nbsp;初始化 DashScope Embedding 模型</div>
#         <div><span style="color:#4fc3f7">02</span> &nbsp;配置 UnstructuredReader 解析器</div>
#         <div><span style="color:#4fc3f7">03</span> &nbsp;SimpleDirectoryReader 递归加载</div>
#         <div><span style="color:#4fc3f7">04</span> &nbsp;PGVectorStore 连接与初始化</div>
#         <div><span style="color:#4fc3f7">05</span> &nbsp;切片 → 向量化 → pgvector 写入</div>
#     </div>
#     """, unsafe_allow_html=True)

#     st.markdown("### ⬡ Supported Formats")
#     st.markdown("""
#     <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:4px">
#         <span class="file-ext-badge">PDF</span>
#         <span class="file-ext-badge">DOCX</span>
#         <span class="file-ext-badge">DOC</span>
#         <span class="file-ext-badge">MD</span>
#         <span class="file-ext-badge">TXT</span>
#         <span class="file-ext-badge">HTML</span>
#     </div>
#     """, unsafe_allow_html=True)


# # ─── 入库执行 ────────────────────────────────────────────────────────────────

# if do_ingest:
#     files = st.session_state.scanned_files
#     if not files:
#         st.error("⚠ 请先点击 SCAN DIR 扫描文件目录")
#     else:
#         progress_ph.progress(0.0)
#         simulate_ingest(
#             file_dir       = st.session_state.file_dir,
#             log_container  = log_ph,
#             pipeline_container = pipeline_ph,
#             progress_bar   = progress_ph,
#             metrics_container  = metrics_ph,
#             files          = files,
#         )
#         st.balloons()

"""
方圆智版 · 主入口
运行: streamlit run app.py
"""
import streamlit as st
 
st.switch_page("pages/ingest_ui.py")