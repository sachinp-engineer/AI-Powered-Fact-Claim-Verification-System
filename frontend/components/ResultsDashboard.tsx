import { AnalyzeResponse } from "@/types/report";
import { ClaimCard } from "@/components/ClaimCard";

export function ResultsDashboard({ report }: { report: AnalyzeResponse }) {
  return (
    <section className="space-y-6">
      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Claims Verified</p>
          <p className="mt-2 font-display text-3xl font-bold text-ink">{report.meta.total_claims}</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Average Confidence</p>
          <p className="mt-2 font-display text-3xl font-bold text-ink">{report.meta.average_confidence}%</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">AI-Generated Probability</p>
          <p className="mt-2 font-display text-3xl font-bold text-ink">{report.ai_generated_probability}%</p>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Original Text</p>
        <p className="mt-2 max-h-44 overflow-auto text-sm leading-relaxed text-slate-700">{report.original_text}</p>
      </div>

      <div className="space-y-4">
        {report.claims.map((claim, idx) => (
          <ClaimCard key={`${claim.claim}-${idx}`} claim={claim} index={idx} />
        ))}
      </div>
    </section>
  );
}
