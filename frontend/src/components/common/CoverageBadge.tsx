import React from 'react';
import { Database, AlertCircle } from 'lucide-react';

interface CoverageBadgeProps {
  coveragePct: number;
  size?: 'sm' | 'md';
  showCautionNote?: boolean;
}

export const CoverageBadge: React.FC<CoverageBadgeProps> = ({
  coveragePct,
  size = 'md',
  showCautionNote = false,
}) => {
  const pct = Math.max(0, Math.min(100, Math.round(coveragePct || 0)));

  // Neutral analytical styling — never green for low data, never red solely for missing data
  let colorClass = 'text-slate-700 border-slate-200 bg-slate-100';
  if (pct >= 80) {
    colorClass = 'text-cyan-800 border-cyan-200 bg-cyan-50';
  } else if (pct >= 40) {
    colorClass = 'text-sky-800 border-sky-200 bg-sky-50';
  } else {
    colorClass = 'text-slate-700 border-slate-200 bg-slate-100';
  }

  const sizeClass = size === 'sm' ? 'text-[11px] px-2 py-0.5' : 'text-xs px-2.5 py-1';

  return (
    <div className="inline-flex flex-col gap-1">
      <span
        className={`inline-flex items-center gap-1.5 rounded border font-mono ${colorClass} ${sizeClass}`}
        title={`Data Coverage: ${pct}%. Incomplete records do NOT imply low risk.`}
      >
        <Database size={12} className="opacity-70 shrink-0" aria-hidden="true" />
        <span>{pct}% COVERAGE</span>
      </span>

      {showCautionNote && pct < 100 && (
        <p className="text-[11px] text-slate-500 flex items-center gap-1">
          <AlertCircle size={12} className="text-slate-500 shrink-0" />
          <span>Assessment based on partial available records ({pct}%). Interpretation should consider limited data coverage.</span>
        </p>
      )}
    </div>
  );
};
