import React from 'react';
import type { DimensionScoreDetail } from '../../api/types';
import { DollarSign, FileCheck, Activity, Users, FileText, AlertCircle } from 'lucide-react';

interface DimensionCardsGridProps {
  dimensions: Record<string, DimensionScoreDetail>;
}

export const DimensionCardsGrid: React.FC<DimensionCardsGridProps> = ({ dimensions }) => {
  const meta: Record<
    string,
    { label: string; icon: React.FC<{ size?: number; className?: string }> }
  > = {
    Financial: { label: 'Financial', icon: DollarSign },
    Compliance: { label: 'Compliance', icon: FileCheck },
    Operational: { label: 'Operational', icon: Activity },
    Relationship: { label: 'Relationship', icon: Users },
    Evidence: { label: 'Evidence', icon: FileText },
  };

  return (
    <div className="space-y-3">
      <div>
        <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
          Dimension Risk Evaluation
        </h2>
        <p className="text-sm text-[#5F7183] mt-0.5">
          Standardized 0–100 evaluations across 5 analytical dimensions with approved weights.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        {Object.entries(meta).map(([dimKey, info]) => {
          const detail = dimensions[dimKey];
          const Icon = info.icon;
          const isAvailable = detail?.available ?? false;
          const score = detail?.score;
          const weight = detail?.weight ?? 20;

          return (
            <div
              key={dimKey}
              className={`p-4 rounded-xl border flex flex-col justify-between transition-colors ${
                isAvailable
                  ? 'bg-white border-[#D7E1EA] shadow-xs'
                  : 'bg-[#F4F7FA] border-dashed border-[#C4D2DF]'
              }`}
            >
              <div>
                <div className="flex items-center justify-between gap-1 mb-2">
                  <div className="flex items-center gap-1.5">
                    <Icon size={15} className={isAvailable ? 'text-[#0B3D62] shrink-0' : 'text-[#5F7183] shrink-0'} />
                    <span className="text-sm font-bold text-[#17212B]">
                      {info.label}
                    </span>
                  </div>
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-[#F4F7FA] text-[#0B3D62] border border-[#D7E1EA]">
                    {weight}%
                  </span>
                </div>

                {/* Score or Not Assessed */}
                <div className="my-2">
                  {isAvailable && score != null ? (
                    <div className="flex items-baseline gap-1 font-sans">
                      <span className="text-3xl font-bold text-[#17212B]">
                        {score.toFixed(1)}
                      </span>
                      <span className="text-xs text-[#5F7183]">/ 100</span>
                    </div>
                  ) : (
                    <div className="text-xs font-semibold text-[#5F7183] italic py-1 flex items-center gap-1.5">
                      <AlertCircle size={14} className="text-[#5F7183]" />
                      <span>Not Assessed</span>
                    </div>
                  )}
                </div>
              </div>

              {/* Status & Subtext */}
              <div className="pt-2.5 border-t border-[#EAF0F6] text-xs space-y-1">
                <div className="flex items-center justify-between text-[#5F7183]">
                  <span>Status:</span>
                  <span className={isAvailable ? 'text-[#166534] font-semibold' : 'text-[#5F7183]'}>
                    {isAvailable ? 'Assessed' : 'Data Missing'}
                  </span>
                </div>

                {isAvailable && detail.contributing_families && (
                  <div className="text-[#5F7183] truncate">
                    <span className="text-[#1268A8] font-medium">
                      {detail.contributing_families.length > 0
                        ? detail.contributing_families.join(', ')
                        : 'No active signals'}
                    </span>
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
