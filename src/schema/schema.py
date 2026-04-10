# app/schema/schema.py
from typing import Any, Literal, NotRequired

from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from schema.models import AllModelEnum, DeepseekModelName


class AgentInfo(BaseModel):
    """可用 Agent 的基本信息"""
    key: str = Field(description="Agent 标识", examples=["chatbot"])
    description: str = Field(description="Agent 描述", examples=["制版专业问答助手"])


class UserInput(BaseModel):
    """前端发给后端的请求体"""
    message: str = Field(
        description="用户输入的消息",
        examples=["西装领口怎么制版？"],
    )
    model: AllModelEnum | None = Field(
        description="指定使用的模型，不传则用服务端默认模型",
        default=None,
        examples=[DeepseekModelName.DEEPSEEK_CHAT],
    )
    thread_id: str | None = Field(
        description="会话 ID，用于多轮对话的上下文持久化",
        default=None,
        examples=["847c6285-8fc9-4560-a83f-4e6285809254"],
    )


class StreamInput(UserInput):
    """流式请求体，继承 UserInput"""
    stream_tokens: bool = Field(
        description="是否逐 token 流式推送",
        default=True,
    )


class ToolCall(TypedDict):
    """工具调用信息"""
    name: str
    args: dict[str, Any]
    id: str | None
    type: NotRequired[Literal["tool_call"]]


class ChatMessage(BaseModel):
    """后端返回给前端的消息体"""
    type: Literal["human", "ai", "tool", "custom"] = Field(
        description="消息角色",
        examples=["ai"],
    )
    content: str = Field(
        description="消息内容",
        examples=["西装领口制版需要先测量..."],
    )
    tool_calls: list[ToolCall] = Field(default=[])
    tool_call_id: str | None = Field(default=None)
    run_id: str | None = Field(
        description="本次运行 ID",
        default=None,
    )
    thread_id: str | None = Field(          # ✅ 新增，service.py 需要返回给前端
        description="会话 ID，前端下次请求带上实现多轮对话",
        default=None,
    )
    response_metadata: dict[str, Any] = Field(default={})

    def pretty_repr(self) -> str:
        base_title = self.type.title() + " Message"
        padded = " " + base_title + " "
        sep_len = (80 - len(padded)) // 2
        sep = "=" * sep_len
        second_sep = sep + "=" if len(padded) % 2 else sep
        title = f"{sep}{padded}{second_sep}"
        return f"{title}\n\n{self.content}"

    def pretty_print(self) -> None:
        print(self.pretty_repr())  # noqa: T201


class ChatHistoryInput(BaseModel):
    """查询历史消息的请求体"""
    thread_id: str = Field(
        description="会话 ID",
        examples=["847c6285-8fc9-4560-a83f-4e6285809254"],
    )


class ChatHistory(BaseModel):
    """历史消息响应体"""
    messages: list[ChatMessage]


class Feedback(BaseModel):
    """用户反馈"""
    rating: int = Field(description="评分", ge=1, le=5)
    comment: str | None = Field(description="评论", default=None)


class ServiceMetadata(BaseModel):
    """服务元数据"""
    version: str = Field(description="服务版本")
    description: str = Field(description="服务描述")


class FeedbackResponse(BaseModel):
    status: Literal["success"] = "success"