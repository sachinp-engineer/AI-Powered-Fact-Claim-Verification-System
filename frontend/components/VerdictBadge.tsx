import clsx from "clsx";
import { Verdict } from "@/types/report";

const styles: Record<Verdict, string> = {
  TRUE: "bg-emerald-100 text-emerald-800 border-emerald-300",
  FALSE: "bg-rose-100 text-rose-800 border-rose-300",
  "PARTIALLY TRUE": "bg-amber-100 text-amber-800 border-amber-300",
  UNVERIFIABLE: "bg-slate-100 text-slate-700 border-slate-300",
};

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full border px-3 py-1 text-xs font-semibold tracking-wide",
        styles[verdict]
      )}
    >
      {verdict}
    </span>
  );
}
