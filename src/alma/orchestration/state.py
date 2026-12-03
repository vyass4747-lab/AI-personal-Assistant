
from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class AlmaState(TypedDict):
    """
    Stores the current conversation state
    throughout the ALma workflow.
    """

    messages: Annotated[list[AnyMessage], add_messages]
