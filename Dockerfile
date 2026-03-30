# 使用官方极简版 Python 3.12 镜像
FROM python:3.12-slim

# 设置工作目录
WORKDIR /app

# 🎯 核心黑科技：直接装在系统级，并开启字节码预编译加速
ENV UV_PROJECT_ENVIRONMENT="/usr/local/"
ENV UV_COMPILE_BYTECODE=1

# 1. 先把设计图和物料清单拿进来（利用 Docker 缓存机制）
COPY pyproject.toml .
COPY uv.lock .

# 2. 安装 uv 切割机，并按照清单精准进货（不装开发工具，保持瘦身）
RUN pip install --no-cache-dir uv
RUN uv sync --frozen --no-install-project --no-dev

# 3. 进货完毕后，再把咱们自己的核心业务代码搬进来
# （注意：请确保您的核心代码都在 app 和 scripts 文件夹里）
COPY app/ ./app/
COPY scripts/ ./scripts/

# 4. 启动 FastAPI 总电闸
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]