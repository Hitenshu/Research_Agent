from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query : str) -> str:
    """Search the web for recent information about topic. Returns Titles, URLs, and Content"""
    results = tavily.search(query=query,max_results=5)

    out = []

    for r in results['results']:
        out.append(
            f"\nTitle: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n"

        )
    return "\n--------\n".join(out)

#print(web_search.invoke("tell me the upcoming movies in dec 2026"))


@tool
def scrape_url(url: str)->str:
    """Scrape and return clean text content from given url."""
    try:
        resp = requests.get(url, timeout=10, headers={'User-Agent': "Mozilla/5.0"})
        soup = BeautifulSoup(resp.text,"html.parser")
        for tag in soup(["script","style","nav","footer"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[:2000]
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"

#print(scrape_url.invoke("https://en.wikipedia.org/wiki/Avengers:_Doomsday"))