import React from 'react';
import { Cpu } from 'lucide-react';

interface MLObservationBadgeProps {
  present: boolean;
  size?: 'sm' | 'md';
}

export const MLObservationBadge: React.FC<MLObservationBadgeProps> = ({
  present,
  size = 'md',
}) => {
  if (!present) {
    return (
      <span className="text-xs text-[#5F7183]">
        None
      </span>
    );
  }

  const sizeClass = size === 'sm' ? 'text-[11px] px-2 py-0.5' : 'text-xs px-2.5 py-1';

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-md border font-medium bg-[#EAF4FB] text-[#0B3D62] border-[#D7E1EA] ${sizeClass}`}
      title="AI Statistical Observation: Unsupervised anomaly pattern identified in cohort. Requires contextual human review."
    >
      <Cpu size={12} className="text-[#1268A8] shrink-0" aria-hidden="true" />
      <span>ML OBSERVATION</span>
    </span>
  );
};
