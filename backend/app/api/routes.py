from fastapi import APIRouter, HTTPException
from urllib.parse import urlparse

from app.models.schemas import VerifyRequest, VerifyResponse, AnalyzeRequest, AnalyzeResponse, HealthResponse
from app.pipeline import FactCheckPipeline
from app.services.fetcher import fetch_text_from_url, normalize_text
from app.services.search import SearchService

router = APIRouter()
pipeline: FactCheckPipeline | None = None


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    search_ready = SearchService().is_ready()
    return HealthResponse(status="ok", llm_ready=True, search_ready=search_ready)


@router.post("/verify", response_model=VerifyResponse)
async def verify(request: VerifyRequest) -> VerifyResponse:
    try:
        global pipeline
        if pipeline is None:
            pipeline = FactCheckPipeline()

        # Check if input is a URL
        parsed = urlparse(request.input)
        is_url = parsed.scheme in ('http', 'https') and parsed.netloc
        
        if is_url:
            text = await fetch_text_from_url(request.input)
            source_url = request.input
        else:
            text = normalize_text(request.input)
            source_url = None

        if not text or len(text) < 20:
            raise HTTPException(status_code=400, detail="Input text is too short for verification.")

        # Run the pipeline and convert to new format
        report = await pipeline.run(original_text=text, source_url=source_url)
        
        # Convert legacy AnalyzeResponse to new VerifyResponse format
        claims = []
        for claim_analysis in report.claims:
            sources = [
                {
                    "title": evidence.title,
                    "snippet": evidence.snippet,
                    "url": evidence.url
                }
                for evidence in claim_analysis.evidence
            ]
            
            claims.append({
                "claim": claim_analysis.claim,
                "label": claim_analysis.verdict.value,
                "confidence": claim_analysis.confidence / 100.0,  # Convert 0-100 to 0-1
                "explanation": claim_analysis.explanation,
                "sources": sources
            })
        
        return VerifyResponse(claims=claims)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to verify content: {exc}") from exc


@router.get("/favicon.ico")
async def favicon() -> None:
    return None


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    try:
        global pipeline
        if pipeline is None:
            pipeline = FactCheckPipeline()

        source_url = str(request.url) if request.url else None
        if request.url:
            text = await fetch_text_from_url(str(request.url))
        else:
            text = normalize_text(request.text or "")

        if not text or len(text) < 20:
            raise HTTPException(status_code=400, detail="Input text is too short for verification.")

        report = await pipeline.run(original_text=text, source_url=source_url)
        return report
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to analyze content: {exc}") from exc
