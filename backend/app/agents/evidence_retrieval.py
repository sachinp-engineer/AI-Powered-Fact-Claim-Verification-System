import asyncio
from typing import List

from app.models.schemas import EvidenceItem
from app.services.search import SearchService


class EvidenceRetrievalAgent:
    def __init__(self) -> None:
        self.search_service = SearchService()
        self.retry_suffixes = ["fact", "truth", "wiki", "official", "verified"]

    async def _fetch(self, queries: list[str], seen_urls: set[str]) -> list[EvidenceItem]:
        tasks = [self.search_service.search(query=q, max_results=5) for q in queries]
        all_results = await asyncio.gather(*tasks, return_exceptions=True)

        evidence: List[EvidenceItem] = []

        for result in all_results:
            if isinstance(result, Exception):
                continue
            for row in result:
                url = row.get("url", "")
                if not url or url in seen_urls:
                    continue
                seen_urls.add(url)
                evidence.append(
                    EvidenceItem(
                        title=row.get("title", "Untitled"),
                        url=url,
                        source=row.get("source", "Unknown"),
                        snippet=row.get("snippet", ""),
                        relevance_score=row.get("score", 0.5),
                    )
                )

        return evidence

    async def run(self, queries: list[str]) -> list[EvidenceItem]:
        evidence: List[EvidenceItem] = []
        seen_urls: set[str] = set()

        if not queries:
            return []

        evidence.extend(await self._fetch(queries, seen_urls))

        # Retry with stronger fallback queries when no results
        if not evidence:
            fallback_queries = []
            for q in queries:
                for suffix in self.retry_suffixes:
                    fallback_queries.append(f"{q} {suffix}")
            evidence.extend(await self._fetch(fallback_queries, seen_urls))

        # final attempt: broaden to first query with suffixes if still none
        if not evidence and queries:
            fallback_queries = [f"{queries[0]} {suffix}" for suffix in self.retry_suffixes]
            evidence.extend(await self._fetch(fallback_queries, seen_urls))

        evidence.sort(key=lambda x: x.relevance_score, reverse=True)
        return evidence[:max(3, len(evidence))]
