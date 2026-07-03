import re

import httpx
import trafilatura
from bs4 import BeautifulSoup


async def fetch_text_from_url(url: str) -> str:
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        response = await client.get(url)
        response.raise_for_status()
        html = response.text

    # Try trafilatura first (better for article extraction)
    extracted = trafilatura.extract(html, include_comments=False, include_tables=False)
    if extracted:
        return normalize_text(extracted)

    # Fallback to BeautifulSoup
    try:
        soup = BeautifulSoup(html, 'html.parser')
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text from common content areas
        text_parts = []
        for tag in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'article']):
            if tag.get_text().strip():
                text_parts.append(tag.get_text().strip())
        
        if text_parts:
            return normalize_text(' '.join(text_parts))
    except Exception:
        pass

    # Final fallback: strip tags quickly
    rough_text = re.sub(r"<[^>]+>", " ", html)
    return normalize_text(rough_text)


def normalize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text
