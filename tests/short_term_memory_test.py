
from uuid import uuid4

from langchain_core.messages import HumanMessage
from alma.orchestration.graph import get_graph


def test_short_term_memory():
    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 10,
    }

    with get_graph() as graph:

        first = graph.invoke(
            {
                "messages": [
                HumanMessage(
                content=(
                    "My name is Alex. "
                    "For this conversation only, call me Alex. "
                    "Do not save this in long-term memory."
                )
)
                ]
            },
            config=config,
        )

        print("First response:")
        print(first["messages"][-1].content)

        second = graph.invoke(
            {
                "messages": [
                    HumanMessage(
                       content=("What name should you call me?")
                    )
                ]
            },
            config=config,
        )

        print("\nSecond response:")
        print(second["messages"][-1].content)

        assert "Alex" in second["messages"][-1].content

    print("\nPASS: Short-term memory works!")


if __name__ == "__main__":
    test_short_term_memory()
