# Demo Explanation Script (Presentation)

1. Introduce the goal: verify claims from either pasted text or a URL.
2. Show the home page and paste a mixed-accuracy paragraph.
3. Click Analyze and point at the pipeline progress states: extracting, searching, verifying.
4. Open the results dashboard and explain summary cards:
   - total claims
   - average confidence
   - AI-generated probability
5. Expand one claim and explain:
   - verdict badge
   - confidence bar
   - search queries used
   - evidence links/snippets
6. Highlight conflicting viewpoints and how uncertainty is surfaced.
7. Mention engineering details:
   - FastAPI async backend
   - LangChain multi-agent orchestration
   - Tavily search with DuckDuckGo fallback and retry logic
8. Conclude with deployment strategy:
   - frontend on Netlify
   - backend on Render or Railway
