
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from alma.memory.models import Memory


def create_memory(
    db: Session,
    user_id: UUID,
    content: str,
    category: str,
) -> Memory:
    """Create a memory belonging to a specific user."""

    content = content.strip()
    category = category.strip().lower()

    if not content:
        raise ValueError("Memory content cannot be empty.")

    if not category or len(category) > 50:
        raise ValueError("Invalid memory category.")

    memory = Memory(
        user_id=user_id,
        content=content,
        category=category,
    )

    try:
        db.add(memory)
        db.commit()
        db.refresh(memory)
        return memory

    except Exception:
        db.rollback()
        raise


def get_memories(
    db: Session,
    user_id: UUID,
    category: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[Memory]:
    """Retrieve memories belonging only to the specified user."""

    if not 1 <= limit <= 100:
        raise ValueError("Limit must be between 1 and 100.")

    if offset < 0:
        raise ValueError("Offset cannot be negative.")

    statement = select(Memory).where(
        Memory.user_id == user_id
    )

    if category:
        statement = statement.where(
            Memory.category == category.strip().lower()
        )

    statement = (
        statement
        .order_by(Memory.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    return list(db.scalars(statement).all())


def update_memory(
    db: Session,
    user_id: UUID,
    memory_id: UUID,
    content: str | None = None,
    category: str | None = None,
) -> Memory:
    """Update a memory only if it belongs to the specified user."""

    if content is None and category is None:
        raise ValueError("Provide content or category to update.")

    statement = select(Memory).where(
        Memory.id == memory_id,
        Memory.user_id == user_id,
    )

    memory = db.scalar(statement)

    if memory is None:
        raise LookupError("Memory not found.")

    if content is not None:
        content = content.strip()

        if not content:
            raise ValueError("Memory content cannot be empty.")

        memory.content = content

    if category is not None:
        category = category.strip().lower()

        if not category or len(category) > 50:
            raise ValueError("Invalid memory category.")

        memory.category = category

    try:
        db.commit()
        db.refresh(memory)
        return memory

    except Exception:
        db.rollback()
        raise


def delete_memory(
    db: Session,
    user_id: UUID,
    memory_id: UUID,
) -> None:
    """Delete a memory only if it belongs to the specified user."""

    statement = select(Memory).where(
        Memory.id == memory_id,
        Memory.user_id == user_id,
    )

    memory = db.scalar(statement)

    if memory is None:
        raise LookupError("Memory not found.")

    try:
        db.delete(memory)
        db.commit()

    except Exception:
        db.rollback()
        raise
