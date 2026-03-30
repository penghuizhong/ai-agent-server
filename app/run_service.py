# app/run_service.py
import asyncio
import logging
import sys

import uvicorn
from dotenv import load_dotenv

# 🎯 修改点 1：明确绝对路径。
# 因为咱们的执行环境通常在项目根目录，所以要带上 app. 前缀
# （假设您的配置文件在 app/core/config.py，如果叫 settings.py 请自行微调）
from core import settings 

load_dotenv()

if __name__ == "__main__":
    root_logger = logging.getLogger()
    if root_logger.handlers:
        print(
            f"Warning: Root logger already has {len(root_logger.handlers)} handler(s) configured. "
            f"basicConfig() will be ignored. Current level: {logging.getLevelName(root_logger.level)}"
        )

    # 您的日志配置，非常标准
    logging.basicConfig(level=settings.LOG_LEVEL.to_logging_level() if hasattr(settings.LOG_LEVEL, 'to_logging_level') else "INFO")
    
    # 🎯 神来之笔：Windows 异步数据库兼容补丁
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        
    # 🎯 修改点 2：调整 FastAPI 实例的寻址路径
    # 如果您的主路由文件叫 main.py，这里就是 "app.main:app"
    # 如果叫 service.py，这里就是 "app.service:app"
    uvicorn.run(
        "service:app", 
        host=settings.HOST if hasattr(settings, 'HOST') else "0.0.0.0",
        port=settings.PORT if hasattr(settings, 'PORT') else 8000,
        reload=settings.is_dev() if hasattr(settings, 'is_dev') else False,
        timeout_graceful_shutdown=settings.GRACEFUL_SHUTDOWN_TIMEOUT if hasattr(settings, 'GRACEFUL_SHUTDOWN_TIMEOUT') else 5,
    )