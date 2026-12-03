from uuid import uuid4
from alma.memory.database import SessionLocal
from alma.memory.models import User
from alma.memory.memory_store_tool import memory_store
from alma.memory.memory_retrieve_tool import memory_retrieve

def main():
    user_a_id = uuid4()
    user_b_id = uuid4()

    # Create two temporary test users
    with SessionLocal() as db:
        db.add_all([
            User(
                id=user_a_id,
                email=f"alma-test-{user_a_id}@example.com",
                password_hash="TEST_ONLY",
            ),
            User(
                id=user_b_id,
                email=f"alma-test-{user_b_id}@example.com",
                password_hash="TEST_ONLY",
            ),
        ])
        db.commit()

    config_a = {
        "configurable": {"user_id": str(user_a_id)}
    }
    config_b = {
        "configurable": {"user_id": str(user_b_id)}
    }

    test_content = "I am building a personal AI assistant called ALma."

    try:
        # Test 1: Store memory for User A
        store_result = memory_store.invoke(
            {
                "content": test_content,
                "category": "project",
            },
            config=config_a,
        )
        print("\nSTORE RESULT:")
        print(store_result)

        # Test 2: Retrieve User A's memories
        result_a = memory_retrieve.invoke(
            {},
            config=config_a,
        )
        print("\nUSER A MEMORIES:")
        print(result_a)

        assert test_content in result_a
        print("\nPASS: User A can retrieve their memory.")

        # Test 3: User B must not see User A's memory
        result_b = memory_retrieve.invoke(
            {},
            config=config_b,
        )
        print("\nUSER B MEMORIES:")
        print(result_b)

        assert test_content not in result_b
        print("\nPASS: User B cannot access User A's memory.")

    finally:
        # Delete temporary users and their memories
        with SessionLocal() as db:
            for user_id in (user_a_id, user_b_id):
                user = db.get(User, user_id)
                if user:
                    db.delete(user)
            db.commit()

        print("\nTemporary test data cleaned up.")


if __name__ == "__main__":
    main()
