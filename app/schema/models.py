# app/schema/models.py
from enum import StrEnum

class OpenAIModelName(StrEnum):
    GPT_4O = "gpt-4o"
    GPT_4O_MINI = "gpt-4o-mini"

class DeepseekModelName(StrEnum):
    DEEPSEEK_CHAT = "deepseek-chat"
    DEEPSEEK_REASONER = "deepseek-reasoner"

class OllamaModelName(StrEnum):
    QWEN_2_5 = "qwen2.5" # 假设您本地跑 qwen 测试
    LLAMA_3 = "llama3"

# 合并所有支持的模型，供全局类型提示使用
AllModelEnum = OpenAIModelName | DeepseekModelName | OllamaModelName