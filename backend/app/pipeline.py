import asyncio

from app.services.claim_extractor import ClaimExtractor
from app.services.verifier import Verifier
from app.agents.evidence_retrieval import EvidenceRetrievalAgent
from app.agents.query_generation import QueryGenerationAgent
from app.agents.report_generator import ReportGenerator
from app.models.schemas import ClaimAnalysis, VerdictLabel


class FactCheckPipeline:
    def __init__(self) -> None:
        self.claim_extractor = ClaimExtractor()
        self.query_agent = QueryGenerationAgent()
        self.evidence_agent = EvidenceRetrievalAgent()
        self.verifier = Verifier()
        self.report_agent = ReportGenerator()

    async def run(self, original_text: str, source_url: str | None = None):
        claims = await self.claim_extractor.extract_claims(original_text)

        claim_tasks = [self._analyze_claim(claim) for claim in claims]

        claim_results = await asyncio.gather(*claim_tasks) if claim_tasks else []

        return self.report_agent.run(
            original_text=original_text,
            source_url=source_url,
            ai_probability=0.0,
            claim_results=claim_results,
        )

    async def _analyze_claim(self, claim: str) -> ClaimAnalysis:
        queries = await self.query_agent.run(claim)
        evidence = await self.evidence_agent.run(queries)
        verification = await self.verifier.verify(claim, evidence)

        label = verification.get("label", "Unverifiable")
        try:
            verdict = VerdictLabel(label)
        except ValueError:
            verdict = VerdictLabel.UNVERIFIABLE

        confidence = int(round(float(verification.get("confidence", 0.0)) * 100))
        if confidence < 0:
            confidence = 0
        elif confidence > 100:
            confidence = 100

        return ClaimAnalysis(
            claim=claim,
            search_queries=queries,
            verdict=verdict,
            confidence=confidence,
            explanation=verification.get("explanation", "No explanation."),
            evidence=evidence,
            conflicting_viewpoints=verification.get("conflicting_viewpoints", []),
        )
