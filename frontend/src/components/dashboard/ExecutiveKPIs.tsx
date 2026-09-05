import React from 'react';
import { Files, AlertOctagon, Cpu, Database } from 'lucide-react';
import type { DashboardSummaryResponse } from '../../api/types';

interface ExecutiveKPIsProps {
  summary: DashboardSummaryResponse;
}

export const ExecutiveKPIs: React.FC<ExecutiveKPIsProps> = ({ summary }) => {
  const seriousCount = summary.priority_bands['SERIOUS'] || 0;
  const highCount = summary.priority_bands['HIGH'] || 0;
  const priorityReviewTotal = seriousCount + highCount;

  // Authoritative multi-record calculation (40% = 5,311 + 60% = 2,402 + 80% = 3 = 7,716)
  const multiRecordCount = (
    (summary.data_coverage['40.0%'] ?? summary.data_coverage['40-60%'] ?? 0) +
    (summary.data_coverage['60.0%'] ?? summary.data_coverage['60-80%'] ?? 0) +
    (summary.data_coverage['80.0%'] ?? summary.data_coverage['80-100%'] ?? 0)
  );

  const kpis = [
    {
      label: 'Works analysed',
      value: summary.total_canonical_works.toLocaleString(),
      subtext: '26,081 canonical records',
      icon: Files,
      iconColor: 'text-[#0B3D62]',
      iconBg: 'bg-[#EAF4FB] border-[#D7E1EA]',
    },
    {
      label: 'Priority review',
      value: priorityReviewTotal.toLocaleString(),
      subtext: `${seriousCount.toLocaleString()} Serious • ${highCount.toLocaleString()} High`,
      icon: AlertOctagon,
      iconColor: 'text-[#EA580C]',
      iconBg: 'bg-[#FFF7ED] border-[#FED7AA]',
    },
    {
      label: 'AI observations',
      value: summary.ml_observation_present_count.toLocaleString(),
      subtext: 'Statistical anomalies for review',
      icon: Cpu,
      iconColor: 'text-[#1268A8]',
      iconBg: 'bg-[#EAF4FB] border-[#D7E1EA]',
    },
    {
      label: 'Multi-record works',
      value: multiRecordCount.toLocaleString(),
      subtext: 'Linked across stages (≥40% coverage)',
      icon: Database,
      iconColor: 'text-[#0B3D62]',
      iconBg: 'bg-[#F4F7FA] border-[#D7E1EA]',
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {kpis.map((kpi, index) => {
        const Icon = kpi.icon;
        return (
          <div
            key={index}
            className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs flex flex-col justify-between"
          >
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-semibold text-[#5F7183] uppercase tracking-wider">
                {kpi.label}
              </span>
              <div className={`p-2 rounded-lg border ${kpi.iconBg}`}>
                <Icon size={18} className={kpi.iconColor} aria-hidden="true" />
              </div>
            </div>

            <div>
              <div className="text-3xl sm:text-4xl font-bold text-[#17212B] tracking-tight font-sans">
                {kpi.value}
              </div>
              <div className="text-xs text-[#5F7183] mt-1 font-medium">
                {kpi.subtext}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};
