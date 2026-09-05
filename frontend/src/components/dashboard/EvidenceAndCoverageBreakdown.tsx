import React from 'react';
import type { DashboardSummaryResponse } from '../../api/types';
import { Layers, Database } from 'lucide-react';

interface EvidenceAndCoverageBreakdownProps {
  summary: DashboardSummaryResponse;
}

export const EvidenceAndCoverageBreakdown: React.FC<EvidenceAndCoverageBreakdownProps> = ({
  summary,
}) => {
  const evidenceLevels = [
    { key: 'STRONG', label: 'Strong', count: summary.evidence_strength['STRONG'] || 0, pct: summary.evidence_strength_pct['STRONG'] || 0, color: 'bg-blue-600' },
    { key: 'MODERATE', label: 'Moderate', count: summary.evidence_strength['MODERATE'] || 0, pct: summary.evidence_strength_pct['MODERATE'] || 0, color: 'bg-indigo-600' },
    { key: 'LIMITED', label: 'Limited', count: summary.evidence_strength['LIMITED'] || 0, pct: summary.evidence_strength_pct['LIMITED'] || 0, color: 'bg-sky-500' },
    { key: 'NONE', label: 'None', count: summary.evidence_strength['NONE'] || 0, pct: summary.evidence_strength_pct['NONE'] || 0, color: 'bg-slate-400' },
  ];

  const getCovCount = (key1: string, key2: string) =>
    (summary.data_coverage[key1] ?? summary.data_coverage[key2] ?? 0);
  const getCovPct = (key1: string, key2: string) =>
    (summary.data_coverage_pct[key1] ?? summary.data_coverage_pct[key2] ?? 0);

  const coverageBuckets = [
    { key: '80%', label: '80–100% (High)', count: getCovCount('80.0%', '80-100%'), pct: getCovPct('80.0%', '80-100%'), color: 'bg-cyan-600' },
    { key: '60%', label: '60–80% (Substantial)', count: getCovCount('60.0%', '60-80%'), pct: getCovPct('60.0%', '60-80%'), color: 'bg-teal-600' },
    { key: '40%', label: '40–60% (Moderate)', count: getCovCount('40.0%', '40-60%'), pct: getCovPct('40.0%', '40-60%'), color: 'bg-sky-600' },
    { key: '20%', label: '20–40% (Partial)', count: getCovCount('20.0%', '20-40%'), pct: getCovPct('20.0%', '20-40%'), color: 'bg-slate-500' },
    { key: '0-20%', label: '0–20% (Single Export)', count: getCovCount('0.0%', '0-20%'), pct: getCovPct('0.0%', '0-20%'), color: 'bg-slate-400' },
  ];

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      {/* Evidence Strength Panel */}
      <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-xs flex flex-col justify-between">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Layers size={16} className="text-blue-600" aria-hidden="true" />
            <h3 className="text-sm font-bold text-slate-900">
              Evidence Strength Distribution
            </h3>
          </div>
          <p className="text-xs text-slate-500 mb-4 leading-relaxed">
            Reflects independent corroboration across signal families, not raw alert count.
          </p>

          <div className="space-y-3">
            {evidenceLevels.map((lvl) => (
              <div key={lvl.key} className="space-y-1">
                <div className="flex items-center justify-between text-xs font-mono">
                  <span className="text-slate-700 font-sans font-medium">{lvl.label}</span>
                  <span className="text-slate-600">
                    {lvl.count.toLocaleString()}{' '}
                    <span className="text-slate-400">({lvl.pct.toFixed(1)}%)</span>
                  </span>
                </div>
                <div className="w-full h-1.5 rounded-full bg-slate-100 overflow-hidden">
                  <div
                    className={`h-full ${lvl.color}`}
                    style={{ width: `${lvl.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-500">
          Evaluated via global connected components to prevent inflation from dependent signals.
        </div>
      </div>

      {/* Data Coverage Panel */}
      <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-xs flex flex-col justify-between">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <Database size={16} className="text-cyan-600" aria-hidden="true" />
            <h3 className="text-sm font-bold text-slate-900">
              Record Coverage Distribution
            </h3>
          </div>
          <p className="text-xs text-slate-500 mb-4 leading-relaxed">
            Measures completeness of underlying records across sanction, expenditure, and completion.
          </p>

          <div className="space-y-3">
            {coverageBuckets.map((bucket) => (
              <div key={bucket.key} className="space-y-1">
                <div className="flex items-center justify-between text-xs font-mono">
                  <span className="text-slate-700 font-sans font-medium">{bucket.label}</span>
                  <span className="text-slate-600">
                    {bucket.count.toLocaleString()}{' '}
                    <span className="text-slate-400">({bucket.pct.toFixed(1)}%)</span>
                  </span>
                </div>
                <div className="w-full h-1.5 rounded-full bg-slate-100 overflow-hidden">
                  <div
                    className={`h-full ${bucket.color}`}
                    style={{ width: `${bucket.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="mt-4 pt-3 border-t border-slate-100 text-[11px] text-slate-600">
          <span className="text-slate-800 font-semibold">Critical Principle:</span> Partial records represent data gaps, not low risk. Missing fields are never treated as zero risk.
        </div>
      </div>
    </div>
  );
};
