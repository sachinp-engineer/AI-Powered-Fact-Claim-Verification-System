"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { SearchCheck, Sparkles } from "lucide-react";
import { analyzePayload } from "@/lib/api";
import { AnalyzeResponse } from "@/types/report";
import { ResultsDashboard } from "@/components/ResultsDashboard";

function isUrl(value: string): boolean {
  try {
    const parsed = new URL(value);
    return ["http:", "https:"].includes(parsed.protocol);
  } catch {
    return false;
  }
}

export default function HomePage() {
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState("");

  const onAnalyze = async () => {
    setError("");
    setReport(null);

    const clean = input.trim();
    if (!clean) {
      setError("Please enter article text or a URL.");
      return;
    }

    setLoading(true);
    try {
      const payload = isUrl(clean) ? { url: clean } : { text: clean };
      const response = await analyzePayload(payload);
      setReport(response);
      setInput(""); // Clear input after successful analysis
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unexpected error occurred.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="grid-pattern min-h-screen px-4 py-8 md:px-8">
      <div className="mx-auto max-w-6xl space-y-8">
        <motion.section
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          className="rounded-3xl border border-slate-200 bg-white/90 p-6 shadow-soft backdrop-blur md:p-8"
        >
          <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="mb-2 inline-flex items-center gap-2 rounded-full bg-teal-100 px-3 py-1 text-xs font-semibold uppercase tracking-wide text-ocean">
                <Sparkles className="h-3 w-3" /> TruthLens
              </p>
              <h1 className="font-display text-3xl font-bold leading-tight md:text-4xl">
                AI-Based Fact-Check & Claim Verification System
              </h1>
              <p className="mt-2 max-w-2xl text-sm text-slate-600 md:text-base">
                Paste text or provide an article URL to extract claims, retrieve evidence, verify accuracy, and generate a citation-backed report.
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-base px-4 py-3 text-xs text-slate-600">
              Multi-Agent Pipeline: Extracting → Searching → Verifying
            </div>
          </div>

          <div className="space-y-4">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Paste article text or https://example.com/article"
              className="h-44 w-full rounded-2xl border border-slate-300 bg-white p-4 text-sm outline-none transition focus:border-ocean focus:ring-2 focus:ring-teal-200"
            />

            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={onAnalyze}
                disabled={loading}
                className="inline-flex items-center gap-2 rounded-xl bg-ink px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <SearchCheck className="h-4 w-4" /> {loading ? "Processing..." : "Analyze Content"}
              </button>
              <p className="text-xs text-slate-500">Supports text and URL ingestion with evidence search fallback.</p>
            </div>

            {error && <p className="rounded-xl bg-rose-50 p-3 text-sm text-rose-700">{error}</p>}
          </div>
        </motion.section>

        {report && (
          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
            <ResultsDashboard report={report} />
          </motion.div>
        )}
      </div>
    </main>
  );
}
