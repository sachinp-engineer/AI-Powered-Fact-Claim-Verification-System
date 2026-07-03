"use client";

import { useState } from "react";
import { ChevronDown, ChevronUp, Link as LinkIcon } from "lucide-react";
import { ClaimAnalysis } from "@/types/report";
import { ConfidenceBar } from "@/components/ConfidenceBar";
import { VerdictBadge } from "@/components/VerdictBadge";

export function ClaimCard({ claim, index }: { claim: ClaimAnalysis; index: number }) {
  const [open, setOpen] = useState(false);

  return (
    <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <button
        type="button"
        onClick={() => setOpen((s) => !s)}
        className="flex w-full items-start justify-between gap-4 text-left"
      >
        <div>
          <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Claim {index + 1}</p>
          <h4 className="font-semibold leading-relaxed text-ink">{claim.claim}</h4>
        </div>
        <div className="flex items-center gap-3">
          <VerdictBadge verdict={claim.verdict} />
          {open ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
        </div>
      </button>

      {open && (
        <div className="mt-4 space-y-4 border-t border-slate-100 pt-4">
          <ConfidenceBar value={claim.confidence} />

          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Reasoning</p>
            <p className="mt-1 text-sm leading-relaxed text-slate-700">{claim.explanation}</p>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Search Queries</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {claim.search_queries.map((query) => (
                <span key={query} className="rounded-full bg-slate-100 px-3 py-1 text-xs text-slate-700">
                  {query}
                </span>
              ))}
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Evidence Sources</p>
            <div className="mt-2 space-y-2">
              {claim.evidence.map((source) => (
                <a
                  key={source.url}
                  href={source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="block rounded-xl border border-slate-200 p-3 transition hover:border-teal-300 hover:bg-teal-50"
                >
                  <p className="font-semibold text-ink">{source.title}</p>
                  <p className="mt-1 line-clamp-2 text-sm text-slate-600">{source.snippet}</p>
                  <p className="mt-2 flex items-center gap-1 text-xs text-slate-500">
                    <LinkIcon className="h-3 w-3" /> {source.source}
                  </p>
                </a>
              ))}
              {!claim.evidence.length && (
                <p className="rounded-lg bg-slate-50 p-3 text-sm text-slate-600">No evidence found for this claim.</p>
              )}
            </div>
          </div>

          {!!claim.conflicting_viewpoints.length && (
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Conflicting Viewpoints</p>
              <ul className="mt-2 space-y-1 text-sm text-slate-700">
                {claim.conflicting_viewpoints.map((view) => (
                  <li key={view}>• {view}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </article>
  );
}
