# AI-Based Fact-Check & Claim Verification System

Production-ready full-stack project for claim verification from text or article URL.

## Tech Stack
- Frontend: Next.js + React + Tailwind CSS
- Backend: FastAPI (Python, async)
- AI/LLM: Gemini (primary) with OpenAI fallback through LangChain
- Search: Tavily (primary) with DuckDuckGo fallback

## Project Structure

```text
GeeksForGeeks/
  backend/
    main.py
    requirements.txt
    .env.example
    app/
      api/routes.py
      agents/
        ai_text_detection.py
        claim_extraction.py
        query_generation.py
        evidence_retrieval.py
        verification.py
        report_generator.py
      core/config.py
      llm/factory.py
      models/schemas.py
      services/fetcher.py
      services/search.py
      utils/parsing.py
      pipeline.py
  frontend/
    app/
      globals.css
      layout.tsx
      page.tsx
    components/
      ClaimCard.tsx
      ConfidenceBar.tsx
      ProcessingSteps.tsx
      ResultsDashboard.tsx
      VerdictBadge.tsx
    lib/api.ts
    types/report.ts
    package.json
    tailwind.config.ts
    postcss.config.js
    tsconfig.json
    .env.example
  docs/
    sample-inputs.md
    example-output.json
    demo-script.md
```

## Multi-Agent Pipeline
1. Claim Extraction Agent
   - Extracts atomic, verifiable claims from source content.
2. Query Generation Agent
   - Produces optimized search queries per claim.
3. Evidence Retrieval Agent
   - Fetches 3-5 sources via Tavily (or DDG fallback), deduplicates, ranks snippets.
4. Verification Agent
   - Compares claim vs evidence and classifies verdict as TRUE/FALSE/PARTIALLY TRUE/UNVERIFIABLE with confidence and reasoning.
5. Report Generator
   - Builds final structured JSON including citations, confidence, and metadata.

Bonus:
- AI-generated text probability estimation agent
- Conflicting viewpoints extraction
- Retry handling + empty evidence handling

## API Endpoints
- `GET /health`
- `POST /analyze`
  - Input: `{ "text": "..." }` or `{ "url": "https://..." }`
  - Output: full verification report JSON

## Backend Setup (FastAPI)

1. Create and activate virtual environment:

```bash
cd backend
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure environment:

```bash
copy .env.example .env
# Fill GEMINI_API_KEY or OPENAI_API_KEY and optional TAVILY_API_KEY
```

4. Run backend:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Frontend Setup (Next.js)

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Configure frontend environment:

```bash
copy .env.example .env.local
```

3. Run frontend:

```bash
npm run dev
```

4. Open:
- http://localhost:3000

## Deployment

### Frontend on Netlify
1. Connect Git repository to Netlify.
2. Set project root to `frontend`.
3. Build command: `npm run build`
4. Publish directory: `.next`
5. Set env var `NEXT_PUBLIC_BACKEND_URL` to deployed backend URL.

### Backend on Render
1. Create Web Service from repository.
2. Root directory: `backend`.
3. Build command: `pip install -r requirements.txt`.
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`.
5. Add environment variables from `backend/.env.example`.

### Backend on Railway
1. Create a new service from repository.
2. Set root directory `backend`.
3. Set start command `uvicorn main:app --host 0.0.0.0 --port $PORT`.
4. Add environment variables.

## Notes
- Tavily key improves evidence quality and ranking; fallback search still works without it.
- For best verification performance, provide content with at least 50 characters.

## Quick Demo Assets
- Sample inputs: `docs/sample-inputs.md`
- Example output: `docs/example-output.json`
- Presentation script: `docs/demo-script.md`
