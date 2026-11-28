
import os

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_tavily import TavilySearch


# Load environment variables
load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY not found in .env")


# Initialize Tavily client
tavily_client = TavilySearch(
    tavily_api_key=TAVILY_API_KEY,
    max_results=5,
    topic="general",
    search_depth="basic",
    include_answer=False,
    include_raw_content=True,
)


@tool
def web_search(query: str) -> str:
    """Search the internet for recent and relevant information about a topic."""

    # 1. Validate input
    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty.")

    try:
        # 2. Execute search
        response = tavily_client.invoke({"query": query})

        results = response.get("results", [])

        if not results:
            return "No relevant search results found."

        # 3. Format results
        formatted_results = []

        for index, result in enumerate(results, start=1):
            title = result.get("title", "Untitled")
            url = result.get("url", "No URL available")
            content = result.get("content", "No content available")

            formatted_results.append(
                f"""
                    Result {index}
                    Title: {title}
                    URL: {url}
                    Content: {content}
                    """
                )

        return "\n".join(formatted_results)

    except Exception as error:
        raise RuntimeError(
            f"Web search failed: {error}"
        ) from error


# Standalone testing
if __name__ == "__main__":
    query = input("What should ALma search for? ").strip()

    try:
        result = web_search.invoke({"query": query})
        print("\n", result)

    except Exception as error:
        print(f"\nError: {error}")
