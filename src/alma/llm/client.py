
import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_groq import ChatGroq


load_dotenv()


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    """Create and return the shared Groq LLM client."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing from environment.")

    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    return ChatGroq(
        api_key=api_key,
        model=model,
        temperature=0.2,
        max_tokens=1000,
    )
