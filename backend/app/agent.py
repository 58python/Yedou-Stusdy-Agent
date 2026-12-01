from agentscope.agent import Agent, ReActConfig
from agentscope.credential import OpenAICredential
from agentscope.formatter import OpenAIChatFormatter
from agentscope.message import Msg, TextBlock
from agentscope.model import OpenAIChatModel

from .config import Settings
from .schemas import ChatMessage

SYSTEM_PROMPT = (
    "你是一个简洁、友好的中文智能助手。"
    "请直接回答用户问题，不要编造工具调用，也不要输出与答案无关的内容。"
)


def create_agent(settings: Settings) -> Agent:
    credential = OpenAICredential(
        id="lihero",
        api_key=settings.api_key,
        base_url=settings.base_url,
    )
    model = OpenAIChatModel(
        credential=credential,
        model=settings.model,
        stream=False,
        formatter=OpenAIChatFormatter(),
        parameters=OpenAIChatModel.Parameters(
            temperature=0.2,
            max_tokens=1024,
        ),
    )
    return Agent(
        name="assistant",
        system_prompt=SYSTEM_PROMPT,
        model=model,
        react_config=ReActConfig(max_iters=3),
    )


def to_agent_messages(history: list[ChatMessage], message: str) -> list[Msg]:
    messages: list[Msg] = []
    for item in history:
        messages.append(
            Msg(
                name=item.role,
                role=item.role,
                content=[TextBlock(text=item.content)],
            )
        )
    messages.append(
        Msg(
            name="user",
            role="user",
            content=[TextBlock(text=message)],
        )
    )
    return messages


def extract_reply_text(message: Msg) -> str:
    parts: list[str] = []
    for block in message.content or []:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and "text" in block:
            parts.append(str(block["text"]))
        elif hasattr(block, "text"):
            parts.append(str(block.text))
    return "\n".join(part for part in parts if part).strip()
