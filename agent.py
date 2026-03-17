from __future__ import annotations

from uuid import uuid4

from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

from config import SYSTEM_PROMPT, get_settings
from tools import TOOLS


settings = get_settings()

llm = ChatOpenAI(
    model=settings.model_name,
    api_key=settings.openai_api_key.get_secret_value(),
    temperature=0,
)

tools = TOOLS

memory = MemorySaver()

agent = create_react_agent(
    model=llm,
    tools=tools,
    checkpointer=memory,
    prompt=SystemMessage(content=SYSTEM_PROMPT),
)


def new_session_config() -> dict:
    return {
        "configurable": {"thread_id": str(uuid4())},
        "recursion_limit": settings.max_iterations,
    }
