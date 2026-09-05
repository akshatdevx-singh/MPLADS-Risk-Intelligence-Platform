import React from 'react';
import type { DashboardSummaryResponse } from '../../api/types';
import { ArrowRightCircle } from 'lucide-react';

interface RecommendedActionsOverviewProps {
  summary: DashboardSummaryResponse;
}

export const RecommendedActionsOverview: React.FC<RecommendedActionsOverviewProps> = ({
  summary,
}) => {
  const actions = summary.recommended_actions || {};
  const actionsPct = summary.recommended_actions_pct || {};

  // Sort by count descending
  const sortedActions = Object.entries(actions).sort(([, a], [, b]) => b - a);

  return (
    <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-xs">
      <div className="mb-4">
        <h3 className="text-sm font-bold text-slate-900">
          Recommended Administrative Next Steps
        </h3>
        <p className="text-xs text-slate-500 mt-0.5">
          Decision-support recommendations for authorized officers based on risk profile and evidence strength
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
        {sortedActions.map(([actionName, count]) => {
          const pct = actionsPct[actionName] || 0;
          return (
            <div
              key={actionName}
              className="p-3.5 rounded-lg border border-slate-200 bg-slate-50/70 flex items-start justify-between gap-3"
            >
              <div className="flex items-start gap-2.5">
                <ArrowRightCircle size={16} className="text-sky-700 mt-0.5 shrink-0" />
                <div>
                  <span className="text-xs font-semibold text-slate-800 block">
                    {actionName}
                  </span>
                  <span className="text-[11px] text-slate-500">
                    Human verification guidance
                  </span>
                </div>
              </div>
              <div className="text-right shrink-0">
                <span className="text-sm font-bold font-mono text-slate-900 block">
                  {count.toLocaleString()}
                </span>
                <span className="text-[11px] font-mono text-slate-500">
                  {pct.toFixed(1)}%
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
