from collections import Counter

from app.models.schemas import AnalyzeResponse, ClaimAnalysis, MetaStats


class ReportGenerator:
    def run(
        self,
        original_text: str,
        source_url: str | None,
        ai_probability: int,
        claim_results: list[ClaimAnalysis],
    ) -> AnalyzeResponse:
        counts = Counter(item.verdict.value for item in claim_results)
        avg_confidence = (
            round(sum(item.confidence for item in claim_results) / len(claim_results), 2)
            if claim_results
            else 0.0
        )

        meta = MetaStats(
            total_claims=len(claim_results),
            verdict_counts=dict(counts),
            average_confidence=avg_confidence,
        )

        return AnalyzeResponse(
            original_text=original_text,
            source_url=source_url,
            ai_generated_probability=ai_probability,
            claims=claim_results,
            meta=meta,
        )
