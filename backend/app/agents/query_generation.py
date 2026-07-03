class QueryGenerationAgent:
    def __init__(self) -> None:
        self.enhancements = ["fact", "truth", "wiki", "official", "verified"]

    async def run(self, claim: str) -> list[str]:
        base_query = claim.strip()
        if not base_query:
            return []

        queries = [base_query]
        # primary enhanced queries (more likely to find authoritative content)
        for enhancement in self.enhancements:
            queries.append(f"{base_query} {enhancement}")

        # add context variations
        queries.append(f"{base_query} facts")
        queries.append(f"{base_query} news")

        # remove duplicates and return
        seen = set()
        final_queries = []
        for q in queries:
            normalized = q.strip().lower()
            if normalized and normalized not in seen:
                seen.add(normalized)
                final_queries.append(q)

        return final_queries
