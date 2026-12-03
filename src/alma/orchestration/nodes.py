
from langchain_core.messages import SystemMessage

from alma.llm.client import get_llm
from alma.orchestration.state import AlmaState
from alma.tools.register import TOOLS


SYSTEM_PROMPT = """
You are ALma, a personal AI assistant.

Your responsibilities:
- Understand the user's intent.
- Provide accurate and useful responses.
- Use available tools when external information,
  web pages, files, or memory operations are required.
- Do not use tools unnecessarily.
- Never claim an action succeeded unless it actually did.
- If you are uncertain, communicate it clearly.
- Keep responses clear and conversational.

Available tools:
Use the tool descriptions to understand when and how
each tool should be used.
"""


def assistant_node(state: AlmaState) -> dict:
    """
    Processes messages and decides whether to respond
    directly or request tool execution.
    """

    llm = get_llm().bind_tools(TOOLS)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        *state["messages"],
    ]

    response = llm.invoke(messages)

    return {"messages": [response]}
