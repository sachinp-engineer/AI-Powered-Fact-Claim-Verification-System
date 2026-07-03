import asyncio
import json
from typing import Optional

from openai import OpenAI
import google.generativeai as genai

from app.core.config import get_settings


class AIClient:
    def __init__(self):
        settings = get_settings()
        self.openai_client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        if settings.gemini_api_key:
            genai.configure(api_key=settings.gemini_api_key)
            self.gemini_model = genai.GenerativeModel("gemini-2.0-flash")
        else:
            self.gemini_model = None

    async def call_openai(self, prompt: str) -> Optional[str]:
        """Call OpenAI API with the given prompt."""
        if not self.openai_client:
            raise Exception("OpenAI API key not configured")

        try:
            response = await asyncio.to_thread(
                self.openai_client.chat.completions.create,
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000,
                temperature=0.0,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI API call failed: {str(e)}")

    async def call_gemini(self, prompt: str) -> Optional[str]:
        """Call Gemini API with the given prompt."""
        if not self.gemini_model:
            raise Exception("Gemini API key not configured")

        try:
            response = await asyncio.to_thread(
                self.gemini_model.generate_content,
                prompt
            )
            return response.text.strip()
        except Exception as e:
            raise Exception(f"Gemini API call failed: {str(e)}")

    async def call_ai(self, prompt: str) -> Optional[str]:
        """Call AI with fallback: OpenAI primary, Gemini secondary."""
        # Try OpenAI first
        if self.openai_client:
            try:
                return await self.call_openai(prompt)
            except Exception as e:
                print(f"OpenAI failed, trying Gemini: {e}")

        # Fallback to Gemini
        if self.gemini_model:
            try:
                return await self.call_gemini(prompt)
            except Exception as e:
                print(f"Gemini also failed: {e}")

        # If both fail, log and return None for graceful fallback
        print("Both OpenAI and Gemini APIs are unavailable or failed, falling back to local logic")
        return None


# Global instance
_ai_client: Optional[AIClient] = None


def get_ai_client() -> AIClient:
    """Get or create the global AI client instance."""
    global _ai_client
    if _ai_client is None:
        _ai_client = AIClient()
    return _ai_client


async def call_ai(prompt: str) -> Optional[str]:
    """Convenience function to call AI with fallback."""
    client = get_ai_client()
    return await client.call_ai(prompt)