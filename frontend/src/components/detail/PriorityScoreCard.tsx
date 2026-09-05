import React from 'react';
import type { WorkRiskResponse } from '../../api/types';
import { PriorityBadge } from '../common/PriorityBadge';
import { EvidenceStrengthBadge } from '../common/EvidenceStrengthBadge';
import { RecommendedActionBadge } from '../common/RecommendedActionBadge';
import { MLObservationBadge } from '../common/MLObservationBadge';
import { Network, Layers, Bell } from 'lucide-react';

interface PriorityScoreCardProps {
  risk: WorkRiskResponse;
}

export const PriorityScoreCard: React.FC<PriorityScoreCardProps> = ({ risk }) => {
  return (
    <div className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-6">
      {/* Overall Score & Priority Band */}
      <div className="flex items-center gap-5">
        <div className="flex flex-col items-center justify-center w-28 h-28 rounded-xl bg-[#F4F7FA] border border-[#D7E1EA] p-2 text-center shrink-0 shadow-xs">
          <span className="text-[11px] uppercase font-semibold tracking-wider text-[#5F7183]">
            Priority Score
          </span>
          <span className="text-4xl font-bold text-[#17212B] font-sans my-0.5">
            {risk.overall_priority != null ? risk.overall_priority.toFixed(1) : 'N/A'}
          </span>
          <span className="text-[11px] text-[#5F7183]">out of 100</span>
        </div>

        <div className="space-y-2">
          <div className="flex items-center gap-2 flex-wrap">
            <PriorityBadge band={risk.priority_band} size="lg" />
            <EvidenceStrengthBadge strength={risk.evidence_strength} size="md" />
            <MLObservationBadge present={risk.ml_observation_present} size="md" />
          </div>

          <p className="text-xs text-[#5F7183] italic">
            Preliminary verification triage score — Human verification required
          </p>

          <div className="pt-1">
            <RecommendedActionBadge
              action={risk.recommended_action}
              size="md"
              showLabel={true}
            />
          </div>
        </div>
      </div>

      {/* Fusion Metrics Detail */}
      <div className="grid grid-cols-3 gap-5 border-t md:border-t-0 md:border-l border-[#EAF0F6] pt-4 md:pt-0 md:pl-6 text-center">
        <div>
          <span className="text-xs text-[#5F7183] flex items-center justify-center gap-1">
            <Bell size={13} className="text-[#0B3D62]" />
            <span>Total Signals</span>
          </span>
          <span className="text-xl font-bold text-[#17212B] block mt-1 font-sans">
            {risk.total_signal_count}
          </span>
        </div>

        <div>
          <span className="text-xs text-[#5F7183] flex items-center justify-center gap-1">
            <Layers size={13} className="text-[#0B3D62]" />
            <span>Active Families</span>
          </span>
          <span className="text-xl font-bold text-[#17212B] block mt-1 font-sans">
            {risk.active_substantive_families?.length || 0}
          </span>
        </div>

        <div>
          <span className="text-xs text-[#5F7183] flex items-center justify-center gap-1" title="Effective independent evidence count after graph dependency discounting">
            <Network size={13} className="text-[#0B3D62]" />
            <span>Effective Indep.</span>
          </span>
          <span className="text-xl font-bold text-[#1268A8] block mt-1 font-sans">
            {risk.effective_independent_count?.toFixed(1) || '0.0'}
          </span>
        </div>
      </div>
    </div>
  );
};
