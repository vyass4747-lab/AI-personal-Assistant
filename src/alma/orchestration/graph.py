
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from alma.orchestration.state import AlmaState
from alma.orchestration.nodes import assistant_node
from alma.orchestration.routing import route_after_assistant
from alma.tools.register import TOOLS


def build_graph():
    """
    Builds and compiles the ALma orchestration graph.
    """

    builder = StateGraph(AlmaState)

    # Register workflow nodes
    builder.add_node("assistant", assistant_node)
    builder.add_node("tools", ToolNode(TOOLS))

    # Define workflow entry point
    builder.add_edge(START, "assistant")

    # Decide whether to execute tools or finish
    builder.add_conditional_edges(
        "assistant",
        route_after_assistant,
        {
            "tools": "tools",
            "end": END,
        },
    )

    # Return to assistant after tool execution
    builder.add_edge("tools", "assistant")

    return builder.compile()


# Compiled ALma workflow
graph = build_graph()
