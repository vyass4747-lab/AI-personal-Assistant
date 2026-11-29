
from uuid import UUID

from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool

from alma.memory.database import SessionLocal
from alma.memory.memory_service import create_memory


@tool
def memory_store(
    content: str,
    category: str,
    config: RunnableConfig,
) -> str:
    """Save an important piece of information in the user's long-term memory.
    
    """

    configurable = config.get("configurable", {})
    raw_user_id = configurable.get("user_id")

    if not raw_user_id:
        raise ValueError("Authenticated user context is missing.")

    try:
        user_id = UUID(str(raw_user_id))
    except (ValueError, TypeError):
        raise ValueError("Invalid authenticated user ID.")

    with SessionLocal() as db:
        memory = create_memory(
            db=db,
            user_id=user_id,
            content=content,
            category=category,
        )

        return (
            f"Memory saved successfully. "
            f"Memory ID: {memory.id}"
        )
