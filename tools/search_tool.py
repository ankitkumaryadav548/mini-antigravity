from duckduckgo_search import DDGS
import json

def run_web_search(query, max_results=5):
    """
    Searches DuckDuckGo and returns list of dictionaries with titles, links, and snippets.
    """
    results_list = []
    try:
        with DDGS() as ddgs:
            ddgs_generator = ddgs.text(query, max_results=max_results)
            for r in ddgs_generator:
                results_list.append({
                    "title": r.get("title", "No Title"),
                    "link": r.get("href", ""),
                    "snippet": r.get("body", "No Description")
                })
    except Exception as e:
        # Fallback empty list or mock response on offline/rate-limit
        print(f"DuckDuckGo search error: {str(e)}")
        results_list = [
            {
                "title": f"Fallback Result: {query}",
                "link": "https://www.duckduckgo.com",
                "snippet": f"Could not connect to DuckDuckGo search API due to: {str(e)}. Please try again later."
            }
        ]
    return results_list
