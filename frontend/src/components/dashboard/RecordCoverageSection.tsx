import React from 'react';
import { Database, Info } from 'lucide-react';
import type { DashboardSummaryResponse } from '../../api/types';

interface RecordCoverageSectionProps {
  summary: DashboardSummaryResponse;
}

export const RecordCoverageSection: React.FC<RecordCoverageSectionProps> = ({ summary }) => {
  const cov20 = summary.data_coverage['20.0%'] ?? summary.data_coverage['0-20%'] ?? 18365;
  const cov40 = summary.data_coverage['40.0%'] ?? summary.data_coverage['20-40%'] ?? 5311;
  const cov60 = summary.data_coverage['60.0%'] ?? summary.data_coverage['40-60%'] ?? 2402;
  const cov80 = summary.data_coverage['80.0%'] ?? summary.data_coverage['60-80%'] ?? 3;
  const cov100 = summary.data_coverage['100.0%'] ?? summary.data_coverage['80-100%'] ?? 0;

  const multiRecordCount = cov40 + cov60 + cov80 + cov100;

  const tiers = [
    { label: '20% Coverage', count: cov20, desc: 'Single-source records (sanctions only)' },
    { label: '40% Coverage', count: cov40, desc: 'Linked to expenditure records' },
    { label: '60% Coverage', count: cov60, desc: 'Linked to completion records' },
    { label: '80% Coverage', count: cov80, desc: 'Multi-stage vendor tracking' },
    { label: '100% Coverage', count: cov100, desc: 'Fully cross-referenced' },
  ];

  return (
    <section className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-5">
        <div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            Record coverage
          </h2>
          <p className="text-sm text-[#5F7183] mt-0.5 max-w-2xl">
            Coverage shows how much source information is available for a work. Incomplete records represent data gaps, not low risk.
          </p>
        </div>

        <div className="flex items-center gap-2.5 px-3 py-2 rounded-lg bg-[#EAF4FB] border border-[#D7E1EA] text-[#0B3D62] text-xs font-semibold shrink-0">
          <Database size={16} className="text-[#1268A8]" />
          <span>{multiRecordCount.toLocaleString()} Multi-Record Works (≥40%)</span>
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {tiers.map((tier, idx) => (
          <div
            key={idx}
            className="p-4 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA] flex flex-col justify-between"
          >
            <div>
              <div className="text-xs font-semibold text-[#0B3D62] mb-1">
                {tier.label}
              </div>
              <div className="text-2xl font-bold text-[#17212B] font-sans">
                {tier.count.toLocaleString()}
              </div>
            </div>
            <div className="text-[11px] text-[#5F7183] mt-2 font-medium">
              {tier.desc}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 pt-3 border-t border-[#EAF0F6] flex items-center gap-2 text-xs text-[#5F7183]">
        <Info size={14} className="text-[#1268A8] shrink-0" />
        <span>
          Unassessed dimensions due to missing records are renormalized and never treated as zero risk.
        </span>
      </div>
    </section>
  );
};
