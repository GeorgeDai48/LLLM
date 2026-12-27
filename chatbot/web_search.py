import os
from tavily import TavilyClient

class WebSearch:
    def __init__(self):
        # Retrieve API key
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            raise ValueError("TAVILY_API_KEY environment variable not found.")

        # Initialize Tavily client
        self.client = TavilyClient(api_key=api_key)

    # Search the web
    def search(self, query, max_results=5):
        try:
            results = self.client.search(
                query=query,
                max_results=max_results,
                search_depth="basic"
            )

            # Extract useful information
            search_results = []
            for result in results.get("results", []):
                search_results.append({
                    "title": result.get("title", ""),
                    "url": result.get("url", ""),
                    "content": result.get("content", "")
                })
            return search_results

        except Exception as e:
            print(f"Web search error: {e}")
            return []
