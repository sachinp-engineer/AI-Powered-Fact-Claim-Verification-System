export type Verdict = "TRUE" | "FALSE" | "PARTIALLY TRUE" | "UNVERIFIABLE";

export interface EvidenceItem {
  title: string;
  url: string;
  source: string;
  snippet: string;
  relevance_score: number;
}

export interface ClaimAnalysis {
  claim: string;
  search_queries: string[];
  verdict: Verdict;
  confidence: number;
  explanation: string;
  evidence: EvidenceItem[];
  conflicting_viewpoints: string[];
}

export interface AnalyzeResponse {
  original_text: string;
  source_url?: string;
  ai_generated_probability: number;
  claims: ClaimAnalysis[];
  meta: {
    total_claims: number;
    verdict_counts: Record<string, number>;
    average_confidence: number;
  };
}
