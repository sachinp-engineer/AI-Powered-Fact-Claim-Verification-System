import asyncio
import json

from app.services.ai_client import call_ai


class ClaimExtractor:
    def __init__(self) -> None:
        pass  # No longer need OpenAI client initialization

    async def extract_claims(self, text: str) -> list[str]:
        if not text or len(text.strip()) < 20:
            return []

        prompt = (
            "Extract atomic, factual, verifiable claims from the following text. "
            "Return ONLY a JSON array of claims. No explanations.\n\n"
            f"Text:\n{text.strip()}"
        )

        try:
            response = await call_ai(prompt)
            if response:
                claims = json.loads(response)
                if isinstance(claims, list) and all(isinstance(c, str) for c in claims):
                    final = []
                    for claim in claims:
                        c = claim.strip()
                        if c and c not in final:
                            final.append(c)
                    return final[:15]
            # Explicit fallback when AI returned no answer
            print("AI returned no claims, using sentence-split fallback")
        except Exception as e:
            print(f"AI claim extraction failed: {e}")

        # Fallback to sentence splitting if AI fails
        claims = [s.strip() for s in text.split('.') if s.strip() and len(s.strip()) > 10]
        return claims[:15]
