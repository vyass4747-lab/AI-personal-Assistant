
from uuid import UUID

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from alma.memory.database import SessionLocal
from alma.memory.memory_service import get_memories


@tool
def memory_retrieve(
    config: RunnableConfig,
    category: str | None = None,
    limit: int = 10,
) -> str:
    """Retrieve the authenticated user's saved long-term memories."""

    configurable = config.get("configurable", {})
    raw_user_id = configurable.get("user_id")

    if not raw_user_id:
        raise ValueError("Authenticated user context is missing.")

    try:
        user_id = UUID(str(raw_user_id))
    except (ValueError, TypeError):
        raise ValueError("Invalid authenticated user ID.")

    with SessionLocal() as db:
        memories = get_memories(
            db=db,
            user_id=user_id,
            category=category,
            limit=limit,
        )

    if not memories:
        return "No saved memories found."

    results = []

    for memory in memories:
        results.append(
            f"Memory ID: {memory.id}\n"
            f"Category: {memory.category}\n"
            f"Content: {memory.content}\n"
            f"Created At: {memory.created_at}"
        )

    return "\n\n".join(results)
