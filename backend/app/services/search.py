import asyncio
import re
from typing import Any, Dict, List

import httpx
from bs4 import BeautifulSoup


class SearchService:
    def __init__(self) -> None:
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    async def search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        # Primary: DuckDuckGo HTML scraping
        results = await self._search_duckduckgo_html(query, max_results)

        # Fallback: Wikipedia search API if no DuckDuckGo results
        if not results:
            results = await self._search_wikipedia_api(query, max_results)

        # Retry with a simpler query if still no results
        if not results:
            simplified = " ".join(query.split()[:5])  # First 5 words
            results = await self._search_duckduckgo_html(simplified, max_results)
            if not results:
                results = await self._search_wikipedia_api(simplified, max_results)

        return results

    async def _search_duckduckgo_html(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
        async with httpx.AsyncClient(headers=self.headers, timeout=10.0) as client:
            try:
                response = await client.get(url)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'html.parser')

                results = []
                for result in soup.find_all('div', class_='result'):
                    title_elem = result.find('a', class_='result__a')
                    if not title_elem:
                        continue

                    title = title_elem.get_text(strip=True)
                    href = title_elem.get('href', '')

                    # Extract snippet
                    snippet_elem = result.find('a', class_='result__snippet')
                    if snippet_elem:
                        snippet = snippet_elem.get_text(strip=True)
                    else:
                        # Fallback: get text from result__snippet div or nearby
                        snippet_div = result.find('div', class_='result__snippet')
                        snippet = snippet_div.get_text(strip=True) if snippet_div else ""

                    # Clean URL (DuckDuckGo redirects)
                    if href.startswith('/'):
                        continue  # Skip internal links
                    elif 'duckduckgo.com' in href:
                        # Extract real URL from redirect
                        match = re.search(r'uddg=([^&]+)', href)
                        if match:
                            import urllib.parse
                            href = urllib.parse.unquote(match.group(1))

                    if title and href:
                        results.append({
                            "title": title,
                            "url": href,
                            "source": href.split('/')[2] if '/' in href else "Unknown",
                            "snippet": snippet[:450],
                            "score": 0.6,  # Default score
                        })

                    if len(results) >= max_results:
                        break

                return results
            except Exception as e:
                print(f"Search error: {e}")
                return []

    async def _search_wikipedia_api(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        search_url = "https://en.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": max_results,
        }

        try:
            async with httpx.AsyncClient(timeout=10.0, headers=self.headers) as client:
                response = await client.get(search_url, params=params)
                response.raise_for_status()
                data = response.json()
                search_items = data.get("query", {}).get("search", [])

                results = []
                for item in search_items:
                    title = item.get("title", "Unknown")
                    snippet = re.sub(r"<[^>]+>", "", item.get("snippet", "")).strip()
                    page_url = f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}"
                    results.append({
                        "title": title,
                        "url": page_url,
                        "source": "en.wikipedia.org",
                        "snippet": snippet,
                        "score": 0.8,
                    })
                    if len(results) >= max_results:
                        break

                return results
        except Exception as e:
            print(f"Wikipedia search error: {e}")
            return []

    def is_ready(self) -> bool:
        return True
