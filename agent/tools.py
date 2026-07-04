import os
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

def search_web(query: str) -> str:
    """
    Search the web using DuckDuckGo and return search results.
    Use this tool to find information about recent events, general facts, or topics.
    """
    print(f"[Tool: Web Search] Querying: '{query}'")
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=5)]
            if not results:
                return "No search results found."
            output = []
            for r in results:
                output.append(f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}\n---")
            return "\n".join(output)
    except Exception as e:
        return f"Error searching the web: {str(e)}"

def scrape_webpage(url: str) -> str:
    """
    Fetch the content of a specific webpage by its URL and return its text content.
    Use this tool when search snippets aren't enough and you need full context from a website.
    """
    print(f"[Tool: Web Scraper] Scraping URL: {url}")
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Remove navigation, headers, footers, script, and style tags to clean the content
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.extract()
            
        text = soup.get_text(separator="\n")
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        cleaned_text = "\n".join(chunk for chunk in chunks if chunk)
        
        # Cap the output length to avoid model context limit overflow (approx 4000 characters)
        return cleaned_text[:4000]
    except Exception as e:
        return f"Error scraping web page: {str(e)}"

def write_markdown_report(filename: str, content: str) -> str:
    """
    Save the generated research report as a Markdown (.md) file inside the 'outputs' directory.
    Use this tool ONLY when you have compiled all the research and are ready to save the final report.
    """
    print(f"[Tool: File Writer] Writing report to: {filename}")
    try:
        output_dir = "outputs"
        os.makedirs(output_dir, exist_ok=True)
        
        # Ensure it ends with .md and prevent path traversal
        if not filename.endswith(".md"):
            filename += ".md"
        filename = os.path.basename(filename)
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
            
        return f"Successfully wrote report to absolute path: {os.path.abspath(filepath)}"
    except Exception as e:
        return f"Error writing file: {str(e)}"
