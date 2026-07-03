export function ConfidenceBar({ value }: { value: number }) {
  const safeValue = Math.max(0, Math.min(100, value));
  return (
    <div className="w-full">
      <div className="mb-1 flex justify-between text-xs font-semibold text-slate-600">
        <span>Confidence</span>
        <span>{safeValue}%</span>
      </div>
      <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
        <div
          className="h-full rounded-full bg-gradient-to-r from-ocean via-teal-500 to-cyan-500 transition-all"
          style={{ width: `${safeValue}%` }}
        />
      </div>
    </div>
  );
}
