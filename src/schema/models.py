from enum import StrEnum
from typing import Union


class OpenAIModelName(StrEnum):
    GPT_4O = "gpt-4o"
    GPT_4O_MINI = "gpt-4o-mini"


class DeepseekModelName(StrEnum):
    DEEPSEEK_CHAT = "deepseek-chat"
    DEEPSEEK_REASONER = "deepseek-reasoner"


class OllamaModelName(StrEnum):
    QWEN_2_5 = "qwen2.5"
    LLAMA_3 = "llama3"


# ✅ 用 Union 显式声明，Pydantic 校验更严格
AllModelEnum = Union[OpenAIModelName, DeepseekModelName, OllamaModelName]