import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import type { DashboardSummaryResponse } from '../../api/types';

interface PriorityDistributionChartProps {
  summary: DashboardSummaryResponse;
}

export const PriorityDistributionChart: React.FC<PriorityDistributionChartProps> = ({ summary }) => {
  const bands = [
    {
      key: 'SERIOUS',
      label: 'Serious',
      color: 'bg-[#DC2626]',
      borderColor: 'border-[#DC2626]',
      dotColor: 'bg-[#DC2626]',
      count: summary.priority_bands['SERIOUS'] || 0,
      pct: summary.priority_bands_pct['SERIOUS'] || 0,
    },
    {
      key: 'HIGH',
      label: 'High',
      color: 'bg-[#EA580C]',
      borderColor: 'border-[#EA580C]',
      dotColor: 'bg-[#EA580C]',
      count: summary.priority_bands['HIGH'] || 0,
      pct: summary.priority_bands_pct['HIGH'] || 0,
    },
    {
      key: 'MODERATE',
      label: 'Moderate',
      color: 'bg-[#D97706]',
      borderColor: 'border-[#D97706]',
      dotColor: 'bg-[#D97706]',
      count: summary.priority_bands['MODERATE'] || 0,
      pct: summary.priority_bands_pct['MODERATE'] || 0,
    },
    {
      key: 'LOW',
      label: 'Low',
      color: 'bg-[#16A34A]',
      borderColor: 'border-[#16A34A]',
      dotColor: 'bg-[#16A34A]',
      count: summary.priority_bands['LOW'] || 0,
      pct: summary.priority_bands_pct['LOW'] || 0,
    },
  ];

  return (
    <div className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-5">
        <div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            Where should officers look first?
          </h2>
          <p className="text-sm text-[#5F7183] mt-0.5">
            Priority distribution across 26,081 canonical works based on multi-signal evidence.
          </p>
        </div>

        <Link
          to="/works"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#1268A8] hover:text-[#0B3D62] transition-colors group self-start sm:self-auto"
        >
          <span>View Work Queue</span>
          <ArrowRight size={15} className="group-hover:translate-x-0.5 transition-transform" />
        </Link>
      </div>

      {/* Single Clean Horizontal Distribution Bar */}
      <div className="h-4 w-full rounded-full bg-[#EAF0F6] flex overflow-hidden shadow-inner mb-5">
        {bands.map((band) => (
          <div
            key={band.key}
            style={{ width: `${Math.max(band.pct, 1.2)}%` }}
            className={`${band.color} h-full transition-all`}
            title={`${band.label}: ${band.count.toLocaleString()} (${band.pct.toFixed(1)}%)`}
          />
        ))}
      </div>

      {/* Compact Labels Below the Bar */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-2 border-t border-[#EAF0F6]">
        {bands.map((band) => (
          <Link
            key={band.key}
            to={`/works?priority_band=${band.key}`}
            className="flex items-center gap-3 p-3 rounded-lg border border-transparent hover:border-[#D7E1EA] hover:bg-[#F4F7FA] transition-all group"
          >
            <span className={`w-3 h-3 rounded-full shrink-0 ${band.dotColor}`} />
            <div>
              <div className="text-lg font-bold text-[#17212B] group-hover:text-[#0B3D62] transition-colors">
                {band.count.toLocaleString()}
              </div>
              <div className="text-xs text-[#5F7183] font-medium flex items-center gap-1">
                <span>{band.label}</span>
                <span className="text-[11px] text-[#5F7183]">({band.pct.toFixed(1)}%)</span>
              </div>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
};
