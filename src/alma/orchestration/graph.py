
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from contextlib import contextmanager
from alma.orchestration.state import AlmaState
from alma.orchestration.nodes import assistant_node
from alma.orchestration.routing import route_after_assistant
from alma.tools.register import TOOLS
from alma.orchestration.checkpointer import get_checkpointer


def build_graph(checkpointer):
    """
    Builds and compiles the ALma orchestration graph
    with persistent conversation memory.
    """

    builder = StateGraph(AlmaState)

    builder.add_node("assistant", assistant_node)
    builder.add_node("tools", ToolNode(TOOLS))

    builder.add_edge(START, "assistant")

    builder.add_conditional_edges(
        "assistant",
        route_after_assistant,
        {
            "tools": "tools",
            "end": END,
        },
    )

    builder.add_edge("tools", "assistant")

    return builder.compile(checkpointer=checkpointer)


@contextmanager
def get_graph():
    with get_checkpointer() as checkpointer:
        yield build_graph(checkpointer)
