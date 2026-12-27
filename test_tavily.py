import os
from tavily import TavilyClient

# Initialize Tavily
client = TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")
)

# Perform a test search
response = client.search(
    "Latest developments in artificial intelligence",
    max_results=3
)

# Display results
for result in response["results"]:

    print("Title:", result["title"])
    print("URL:", result["url"])
    print("Content:", result["content"])