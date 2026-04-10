# Dockerfile
FROM python:3.12-slim

WORKDIR /app

# 装到系统级 Python，不建虚拟环境 + 预编译字节码加速启动
ENV UV_PROJECT_ENVIRONMENT="/usr/local/"
ENV UV_COMPILE_BYTECODE=1

# ✅ 关键：把 src/ 加入 Python 模块搜索路径
# 这样 from core.config import settings 才能找到
ENV PYTHONPATH=/app/src

# 安装 uv（用清华镜像加速）
RUN pip install uv --no-cache-dir \
    -i https://pypi.tuna.tsinghua.edu.cn/simple

# 先复制依赖文件（利用 Docker 缓存层，代码变了不用重装依赖）
COPY pyproject.toml uv.lock ./

# 安装依赖（不安装 dev 组，用清华镜像加速）
RUN uv sync --frozen --no-dev \
    --index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 复制项目代码
COPY src/agent/   ./agent/
COPY src/core/    ./core/
COPY src/memory/  ./memory/
COPY src/schema/  ./schema/
COPY src/service/ ./service/
COPY src/run_service.py .

EXPOSE 8000

# 直接用 python，不需要 uv run（因为已装到系统级）
CMD ["python", "run_service.py"]