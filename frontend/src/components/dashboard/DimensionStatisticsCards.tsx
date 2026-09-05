import React from 'react';
import type { DashboardSummaryResponse } from '../../api/types';
import { DollarSign, FileCheck, Activity, Users, FileText } from 'lucide-react';

interface DimensionStatisticsCardsProps {
  summary: DashboardSummaryResponse;
}

export const DimensionStatisticsCards: React.FC<DimensionStatisticsCardsProps> = ({
  summary,
}) => {
  const dimensionsMeta: Record<
    string,
    { label: string; weight: number; icon: React.FC<{ size?: number; className?: string }>; desc: string }
  > = {
    Financial: {
      label: 'Financial Risk',
      weight: 25,
      icon: DollarSign,
      desc: 'Cost benchmarks, utilisation deviations, and expenditure irregularities',
    },
    Compliance: {
      label: 'Compliance Risk',
      weight: 20,
      icon: FileCheck,
      desc: 'Timeline intervals, recommendation-to-sanction delays, and status consistency',
    },
    Operational: {
      label: 'Operational Risk',
      weight: 20,
      icon: Activity,
      desc: 'Execution stalls, inactivity post-sanction, and stalled works',
    },
    Relationship: {
      label: 'Relationship Risk',
      weight: 15,
      icon: Users,
      desc: 'Vendor concentration and repetitive counterparty patterns',
    },
    Evidence: {
      label: 'Evidence Risk',
      weight: 20,
      icon: FileText,
      desc: 'Audit trail completeness and verification record availability',
    },
  };

  const dimStats = summary.dimension_statistics || {};

  return (
    <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-xs">
      <div className="mb-4">
        <h3 className="text-sm font-bold text-slate-900">
          Five Core Risk Dimensions
        </h3>
        <p className="text-xs text-slate-500 mt-0.5">
          Standardized dimension scores (0–100) evaluated only where underlying records exist
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-3">
        {Object.entries(dimensionsMeta).map(([dimKey, meta]) => {
          const stat = dimStats[dimKey] || dimStats[`${dimKey.toLowerCase()}_score`];
          const Icon = meta.icon;
          const assessed = stat?.assessed_count || 0;
          const unassessed = stat?.unassessed_count || 0;
          const mean = stat?.mean != null ? stat.mean.toFixed(1) : 'N/A';
          const median = stat?.median != null ? stat.median.toFixed(1) : 'N/A';

          return (
            <div
              key={dimKey}
              className="p-3.5 rounded-lg border border-slate-200 bg-slate-50/70 flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between gap-1 mb-2">
                  <div className="flex items-center gap-1.5">
                    <Icon size={14} className="text-sky-600 shrink-0" />
                    <span className="text-xs font-bold text-slate-800">
                      {meta.label}
                    </span>
                  </div>
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white border border-slate-200 text-slate-600 shadow-xs">
                    {meta.weight}% wt
                  </span>
                </div>
                <p className="text-[11px] text-slate-500 leading-tight mb-3">
                  {meta.desc}
                </p>
              </div>

              <div className="pt-2 border-t border-slate-200 font-mono text-xs space-y-1">
                <div className="flex justify-between text-slate-500">
                  <span>Assessed:</span>
                  <span className="text-slate-800 font-medium">{assessed.toLocaleString()}</span>
                </div>
                <div className="flex justify-between text-slate-500">
                  <span>Unassessed:</span>
                  <span className="text-slate-500">{unassessed.toLocaleString()}</span>
                </div>
                <div className="flex justify-between text-slate-500 pt-1 border-t border-slate-200">
                  <span>Mean / Med:</span>
                  <span className="text-sky-700 font-semibold">{mean} / {median}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
