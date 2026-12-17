
import os
from contextlib import contextmanager

from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from langgraph.checkpoint.postgres import PostgresSaver


load_dotenv()


def get_database_connection_string() -> str:
    """
    Reads the existing SQLAlchemy DATABASE_URL
    and converts it into a psycopg-compatible URL.
    """

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is missing from environment.")

    url = make_url(database_url)

    # Convert SQLAlchemy dialect URL into a psycopg URL.
    if url.drivername.startswith("postgresql+"):
        url = url.set(drivername="postgresql")

    return url.render_as_string(hide_password=False)


@contextmanager
def get_checkpointer():
    """
    Creates a PostgreSQL-backed LangGraph checkpointer.
    """

    connection_string = get_database_connection_string()

    with PostgresSaver.from_conn_string(connection_string) as checkpointer:
        # Creates checkpoint tables and required schema.
        checkpointer.setup()

        yield checkpointer
