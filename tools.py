
import os
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from tavily import TavilyClient
from langchain.tools import tool

# Load environment variables
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Check Tavily API key
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing from .env")

# Initialize Tavily
tavily = TavilyClient(api_key=TAVILY_API_KEY)


# 1. Web Search Tool
@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information.
    Returns titles, URLs and snippets."""

    results = tavily.search(
        query=query,
        max_results=5
    )

    out = []

    for r in results.get("results", []):
        out.append(
            f"Title: {r.get('title', 'No title')}\n"
            f"URL: {r.get('url', 'No URL')}\n"
            f"Snippet: {r.get('content', '')[:300]}\n"
        )

    if not out:
        return "No search results found."

    return "\n----\n".join(out)


# 2. URL Scraping Tool
@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a webpage."""

    try:
        parsed_url = urlparse(url)

        if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
            return "Invalid URL. Only HTTP and HTTPS URLs are allowed."

        resp = requests.get(
            url,
            timeout=15,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        content = soup.get_text(separator=" ", strip=True)

        return content[:3000] if content else "No readable content found."

    except requests.RequestException as e:
        return f"Could not scrape URL: {str(e)}"

    except Exception as e:
        return f"Unexpected scraping error: {str(e)}"
