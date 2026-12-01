from .agent import create_agent, extract_reply_text, to_agent_messages
from .config import Settings, get_settings
from .schemas import ChatRequest


async def chat(request: ChatRequest, settings: Settings | None = None) -> str:
    settings = settings or get_settings()
    agent = create_agent(settings)
    message = await agent.reply(to_agent_messages(request.history, request.message))
    return extract_reply_text(message)
