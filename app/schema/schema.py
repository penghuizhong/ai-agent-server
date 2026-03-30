# app/schema/schema.py
from typing import Any, Literal, NotRequired
from pydantic import BaseModel, Field, SerializeAsAny
from typing_extensions import TypedDict

# 🎯 修正路径：从咱们自己的 models 里拿枚举
from app.schema.models import AllModelEnum, OpenAIModelName, DeepseekModelName

class AgentInfo(BaseModel):
    key: str = Field(description="Agent 标识符", examples=["pattern-expert"])
    description: str = Field(description="Agent 描述", examples=["方圆智版打版专家"])

class ServiceMetadata(BaseModel):
    agents: list[AgentInfo] = Field(description="可用 Agent 列表")
    models: list[AllModelEnum] = Field(description="可用的大模型列表")
    default_agent: str = Field(description="默认 Agent")
    default_model: AllModelEnum = Field(description="默认模型")

class UserInput(BaseModel):
    """前端发给后端的标准提问数据包"""
    message: str = Field(description="用户的提问", examples=["西装领口不服帖怎么办？"])
    model: SerializeAsAny[AllModelEnum] | None = Field(
        default=None,
        description="指定使用的大模型，默认由系统决定",
        examples=[OpenAIModelName.GPT_4O_MINI, DeepseekModelName.DEEPSEEK_CHAT],
    )
    thread_id: str | None = Field(default=None, description="多轮对话的会话 ID")
    user_id: str | None = Field(default=None, description="用户唯一标识 ID")
    agent_config: dict[str, Any] = Field(default={}, description="透传给 Agent 的额外配置")

class StreamInput(UserInput):
    """流式输出提问数据包"""
    stream_tokens: bool = Field(default=True, description="是否开启打字机流式输出")

class ToolCall(TypedDict):
    name: str
    args: dict[str, Any]
    id: str | None
    type: NotRequired[Literal["tool_call"]]

class ChatMessage(BaseModel):
    """后端返回给前端的标准消息体"""
    type: Literal["human", "ai", "tool", "custom"] = Field(description="消息角色")
    content: str = Field(description="消息正文", examples=["您好，关于领口放码..."])
    tool_calls: list[ToolCall] = Field(default=[], description="触发的工具调用")
    tool_call_id: str | None = Field(default=None)
    run_id: str | None = Field(default=None, description="该次生成的追踪 ID")
    response_metadata: dict[str, Any] = Field(default={}, description="耗时、Token消耗等元数据")
    custom_data: dict[str, Any] = Field(default={}, description="自定义数据")

class Feedback(BaseModel):
    """用户点赞/踩的数据包"""
    run_id: str = Field(description="追踪 ID")
    key: str = Field(description="反馈类型", examples=["human-feedback-stars"])
    score: float = Field(description="反馈分数 (0-1)", examples=[0.8])
    kwargs: dict[str, Any] = Field(default={})

class FeedbackResponse(BaseModel):
    status: Literal["success"] = "success"

class ChatHistoryInput(BaseModel):
    thread_id: str = Field(description="需要查询历史记录的会话 ID")

class ChatHistory(BaseModel):
    messages: list[ChatMessage]