from typing import Literal
from langchain_core.tools import tool
from tavily import TavilyClient
from app.core.config import settings

MAX_CHARS = 3000


@tool
def web_search_tool(query: str, topic: Literal["news", "general"] = "news") -> str:
    """Search the web for recent news and current facts.
    Use this when the post topic may be newer than your training data,
    or needs up-to-date facts, statistics or release details.
    Use topic="news" for recent events and topic="general" for evergreen facts.
    Keep the query short and specific."""
    try:
        client = TavilyClient(api_key=settings.tavily_api_key.get_secret_value())
        response = client.search(
            query=query,
            topic=topic,
            max_results=4,
            search_depth="basic",
        )
    except Exception as e:
        print("web_search_tool error:", e)  # remove later
        return "Search failed. Continue without it."

    parts = [
        f"{r['title']}\n{r['content']}\nSource: {r['url']}"
        for r in response.get("results", [])
    ]
    return "\n\n".join(parts)[:MAX_CHARS] or "No results found."