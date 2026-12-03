
from alma.orchestration.state import AlmaState


def route_after_assistant(state: AlmaState) -> str:
    """
    Determines whether the assistant should execute tools
    or finish the current workflow.
    """

    last_message = state["messages"][-1]

    if getattr(last_message, "tool_calls", None):
        return "tools"

    return "end"
