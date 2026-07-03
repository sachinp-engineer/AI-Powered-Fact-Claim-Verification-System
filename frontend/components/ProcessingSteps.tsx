"use client";

import { motion } from "framer-motion";
import { LoaderCircle } from "lucide-react";

const steps = ["Extracting claims", "Searching evidence", "Verifying claims"];

export function ProcessingSteps({ activeStep }: { activeStep: number }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-surface p-6 shadow-soft">
      <h3 className="font-display text-xl font-bold">Pipeline Progress</h3>
      <div className="mt-5 space-y-3">
        {steps.map((step, idx) => {
          const isActive = idx === activeStep;
          const isDone = idx < activeStep;
          return (
            <motion.div
              key={step}
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: idx * 0.1 }}
              className="flex items-center gap-3"
            >
              <div
                className={`flex h-8 w-8 items-center justify-center rounded-full border text-xs font-bold ${
                  isDone
                    ? "border-emerald-500 bg-emerald-100 text-emerald-700"
                    : isActive
                    ? "border-ocean bg-teal-100 text-ocean"
                    : "border-slate-300 bg-slate-100 text-slate-500"
                }`}
              >
                {isActive ? <LoaderCircle className="h-4 w-4 animate-spin" /> : idx + 1}
              </div>
              <p className={`text-sm ${isActive ? "font-semibold text-ink" : "text-slate-600"}`}>{step}</p>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
