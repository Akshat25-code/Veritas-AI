try:
    from ddgs import DDGS
except Exception:
    # Fallback to older package name if not available in environment
    from duckduckgo_search import DDGS
import requests
from bs4 import BeautifulSoup
import time
import warnings
import random
from utils.cache import GLOBAL_CACHE, cache_key
from observability.metrics import record_cache_event
from utils.retrieval.academic import GLOBAL_ACADEMIC_RETRIEVER

# Suppress warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, module="duckduckgo_search")

class DetectiveAgent:
    def __init__(self):
        self.ddgs = DDGS()
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def search(self, query, max_results=5):
        print(f"[Detective] searching for: {query}", flush=True)
        ck = cache_key("search", query, max_results)
        cached = GLOBAL_CACHE.get(ck)
        if cached is not None:
            record_cache_event(True)
            return cached
        record_cache_event(False)
        try:
            # Retry logic
            for attempt in range(3):
                try:
                    # ddgs and duckduckgo_search both provide a .text() generator API
                    results = list(self.ddgs.text(query, max_results=max_results))
                    if results:
                        GLOBAL_CACHE.set(ck, results)
                        return results
                    time.sleep(1)
                except Exception:
                    time.sleep(1)
            
            # If real search fails, return fallback data (Mock) so the app doesn't crash
            print("[Detective] Search failed. Using fallback data.", flush=True)
            fb = self.get_fallback_data(query)
            GLOBAL_CACHE.set(ck, fb)
            return fb
            
        except Exception as e:
            print(f"Critical Error during search: {e}")
            fb = self.get_fallback_data(query)
            GLOBAL_CACHE.set(ck, fb)
            return fb

    def get_fallback_data(self, query):
        """
        Returns generic fallback data if the internet is down or API fails.
        """
        return [
            {
                "title": f"Overview of {query}",
                "href": "https://en.wikipedia.org/wiki/Main_Page",
                "body": f"This is a fallback result for '{query}'. The live search engine is currently unavailable, but typically this topic involves various viewpoints."
            },
            {
                "title": "Recent discussions on this topic",
                "href": "https://www.reddit.com",
                "body": "Discussions suggest a mix of opinions. Experts generally advise consulting primary sources."
            }
        ]

    def scrape_url(self, url):
        """
        Scrapes the content of a URL.
        """
        if "wikipedia.org" in url or "reddit.com" in url:
            return "Fallback content: Unable to scrape live site."

        print(f"[Detective] scraping: {url}", flush=True)
        ck = cache_key("scrape", url)
        cached = GLOBAL_CACHE.get(ck)
        if cached is not None:
            record_cache_event(True)
            return cached
        record_cache_event(False)
        try:
            response = requests.get(url, headers=self.headers, timeout=3) # Short timeout
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract paragraphs
            paragraphs = soup.find_all('p')
            text = " ".join([p.get_text() for p in paragraphs])
            
            processed = text[:1500] + "..." if len(text) > 1500 else text
            GLOBAL_CACHE.set(ck, processed)
            return processed
        except Exception as e:
            print(f"Failed to scrape {url}: {e}")
            GLOBAL_CACHE.set(ck, "Could not extract content.")
            return "Could not extract content."

    def run(self, query):
        raw_results = self.search(query)
        
        if not raw_results:
            return "No results found. The internet seems silent on this topic."
        
        report = "### 🕵️ Detective's Deep Search Report\n\n"
        report += f"**Search Query:** {query}\n\n"
        
        # Process top 3 results
        for i, res in enumerate(raw_results[:3]):
            title = res['title']
            link = res['href']
            snippet = res['body']
            
            report += f"#### Source {i+1}: [{title}]({link})\n"
            report += f"**Snippet:** {snippet}\n"
            # Deep Scrape
            content = self.scrape_url(link)
            if content and content != "Could not extract content.":
                report += f"**Extracted Content:**\n> {content}\n\n"
            else:
                report += f"**Extracted Content:** (Scraping failed, using snippet only)\n\n"

        # Peer-reviewed academic literature grounding (arXiv / PubMed / Semantic Scholar)
        try:
            academic_papers = GLOBAL_ACADEMIC_RETRIEVER.search_academic_literature(query, max_total=2)
            if academic_papers:
                report += "### 📚 Peer-Reviewed & Primary Academic Literature:\n\n"
                for j, paper in enumerate(academic_papers):
                    p_title = paper.get("title", "Research Paper")
                    p_url = paper.get("url", "#")
                    p_summary = paper.get("summary", "")
                    p_tier = paper.get("tier", "S")
                    p_pub = paper.get("published", "")
                    report += f"#### Academic Source {j+1}: [{p_title}]({p_url})\n"
                    report += f"**Publication Info:** {p_pub} (Tier: {p_tier})\n"
                    report += f"**Abstract / Key Findings:** {p_summary}\n\n"
        except Exception:
            pass
            
        return report

if __name__ == "__main__":
    agent = DetectiveAgent()
    print(agent.run("Latest AI news"))
