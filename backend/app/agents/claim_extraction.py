import re


class ClaimExtractionAgent:
    def __init__(self) -> None:
        pass

    async def run(self, text: str) -> list[str]:
        # Split text into sentences using "."
        sentences = re.split(r'\.\s*', text.strip())
        # Clean and filter claims
        claims = [s.strip() for s in sentences if s.strip() and len(s) > 10]
        return claims[:12]  # Max 12 claims
