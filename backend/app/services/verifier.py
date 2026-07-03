import asyncio
import json
from typing import List

from app.services.ai_client import call_ai
from app.models.schemas import EvidenceItem


class Verifier:
    def __init__(self) -> None:
        pass  # No longer need OpenAI client initialization

    @staticmethod
    def _build_evidence_text(evidence: List[EvidenceItem]) -> str:
        if not evidence:
            return ""
        lines = []
        for idx, item in enumerate(evidence, start=1):
            lines.append(f"{idx}. {item.title} - {item.url} | {item.snippet}")
        return "\n".join(lines)

    async def verify(self, claim: str, evidence: List[EvidenceItem]) -> dict:
        if not claim:
            return {"label": "Unverifiable", "confidence": 0.0, "explanation": "Empty claim"}

        evidence_text = self._build_evidence_text(evidence)

        prompt = f"""
You are a strict fact-checking AI.

Claim:
{claim}

Evidence:
{evidence_text}

Task:
Classify the claim as one of:
- True
- False
- Partially True
- Unverifiable

Rules:
- Use ONLY the provided evidence
- If evidence supports → True
- If evidence contradicts → False
- If mixed → Partially True
- If insufficient → Unverifiable

Return JSON:
{{
  "label": "...",
  "confidence": 0-1,
  "explanation": "..."
}}
"""

        try:
            response = await call_ai(prompt)
            if response:
                payload = json.loads(response)
                label = payload.get("label", "Unverifiable")
                confidence = float(payload.get("confidence", 0.0))
                explanation = payload.get("explanation", "No explanation provided")

                if label not in ["True", "False", "Partially True", "Unverifiable"]:
                    label = "Unverifiable"

                if confidence < 0:
                    confidence = 0.0
                elif confidence > 1:
                    confidence = 1.0

                return {
                    "label": label,
                    "confidence": confidence,
                    "explanation": explanation,
                }
            # Explicit fallback when AI returned no answer
            print("AI returned no text, using local verification fallback")
        except Exception as e:
            print(f"AI verification failed: {e}")

        # Fallback to local heuristic if AI fails
        from app.agents.verification import VerificationAgent
        try:
            agent = VerificationAgent()
            result = await agent.run(claim, evidence)
            return {
                "label": result.get("label", "Unverifiable"),
                "confidence": float(result.get("confidence", 0.0)),
                "explanation": result.get("explanation", "Local verification fallback"),
            }
        except Exception as e:
            return {
                "label": "Unverifiable",
                "confidence": 0.0,
                "explanation": f"Both AI and local verification failed: {e}",
            }
