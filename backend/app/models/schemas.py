from enum import Enum
from typing import List

from pydantic import BaseModel, Field, HttpUrl, model_validator


class VerdictLabel(str, Enum):
    TRUE = "True"
    FALSE = "False"
    PARTIALLY_TRUE = "Partially True"
    UNVERIFIABLE = "Unverifiable"


class VerifyRequest(BaseModel):
    input: str = Field(description="Text content or URL to verify")


class SourceItem(BaseModel):
    title: str
    snippet: str
    url: HttpUrl


class ClaimResult(BaseModel):
    claim: str
    label: VerdictLabel
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    sources: List[SourceItem]


class VerifyResponse(BaseModel):
    claims: List[ClaimResult]


# Legacy schemas for backward compatibility
class AnalyzeRequest(BaseModel):
    text: str | None = Field(default=None, description="Raw text for claim verification")
    url: HttpUrl | None = Field(default=None, description="Article URL to ingest")

    @model_validator(mode="after")
    def validate_input(self) -> "AnalyzeRequest":
        if not self.text and not self.url:
            raise ValueError("Either text or url must be provided.")
        return self


class EvidenceItem(BaseModel):
    title: str
    url: HttpUrl
    source: str
    snippet: str
    relevance_score: float = Field(ge=0, le=1)


class ClaimAnalysis(BaseModel):
    claim: str
    search_queries: List[str]
    verdict: VerdictLabel
    confidence: int = Field(ge=0, le=100)
    explanation: str
    evidence: List[EvidenceItem]
    conflicting_viewpoints: List[str] = Field(default_factory=list)


class MetaStats(BaseModel):
    total_claims: int
    verdict_counts: dict[str, int]
    average_confidence: float


class AnalyzeResponse(BaseModel):
    original_text: str
    source_url: HttpUrl | None = None
    ai_generated_probability: int = Field(ge=0, le=100)
    claims: List[ClaimAnalysis]
    meta: MetaStats


class HealthResponse(BaseModel):
    status: str
    llm_ready: bool
    search_ready: bool
