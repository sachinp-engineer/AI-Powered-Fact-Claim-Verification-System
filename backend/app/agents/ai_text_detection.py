import math
import re

from langchain_core.prompts import ChatPromptTemplate
from tenacity import retry, stop_after_attempt, wait_exponential

from app.llm.factory import get_chat_model
from app.utils.parsing import safe_json_loads


class AITextDetectionAgent:
    def __init__(self) -> None:
        self.llm = get_chat_model(temperature=0)
        self.prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Estimate likelihood text is AI-generated. Output strict JSON: "
                    "{{\"ai_probability\": integer 0-100, \"reason\": \"...\"}}.",
                ),
                ("human", "Text:\n{text}"),
            ]
        )

    @retry(wait=wait_exponential(multiplier=1, min=1, max=6), stop=stop_after_attempt(3), reraise=True)
    async def run(self, text: str) -> int:
        heuristic = self._heuristic_score(text)
        chain = self.prompt | self.llm
        response = await chain.ainvoke({"text": text[:9000]})
        parsed = safe_json_loads(response.content, fallback={"ai_probability": heuristic})
        llm_score = int(parsed.get("ai_probability", heuristic)) if isinstance(parsed, dict) else heuristic
        llm_score = max(0, min(100, llm_score))

        # Blend model signal with local heuristic for stability.
        blended = int(round((0.65 * llm_score) + (0.35 * heuristic)))
        return max(0, min(100, blended))

    def _heuristic_score(self, text: str) -> int:
        words = re.findall(r"\b\w+\b", text)
        if len(words) < 40:
            return 45

        sentence_lengths = [len(re.findall(r"\b\w+\b", s)) for s in re.split(r"[.!?]", text) if s.strip()]
        if not sentence_lengths:
            return 50

        avg = sum(sentence_lengths) / len(sentence_lengths)
        variance = sum((x - avg) ** 2 for x in sentence_lengths) / len(sentence_lengths)
        burstiness = math.sqrt(variance)

        repetitive_phrases = len(re.findall(r"\b(in conclusion|moreover|furthermore|additionally)\b", text.lower()))

        # Lower burstiness and repeated template phrases can indicate AI-like style.
        score = 50
        if burstiness < 5:
            score += 18
        if avg > 22:
            score += 10
        score += min(repetitive_phrases * 4, 16)

        return max(0, min(100, score))
