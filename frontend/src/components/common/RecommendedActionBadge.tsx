import React from 'react';
import { ArrowRightCircle } from 'lucide-react';

interface RecommendedActionBadgeProps {
  action: string;
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
}

export const RecommendedActionBadge: React.FC<RecommendedActionBadgeProps> = ({
  action,
  size = 'md',
  showLabel = false,
}) => {
  const text = action || 'Routine monitoring';

  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-xs px-2.5 py-1',
    lg: 'text-sm px-3 py-1.5 font-medium',
  }[size];

  return (
    <div className="inline-flex flex-col gap-0.5">
      {showLabel && (
        <span className="text-[10px] uppercase font-semibold text-slate-500 tracking-wider">
          Recommended Administrative Next Step
        </span>
      )}
      <span
        className={`inline-flex items-center gap-1.5 rounded-md border border-slate-200 bg-slate-100 text-slate-800 font-medium ${sizeClasses}`}
        title="Decision-support recommendation. Human verification is mandatory."
      >
        <ArrowRightCircle size={13} className="text-slate-600 shrink-0" aria-hidden="true" />
        <span>{text}</span>
      </span>
    </div>
  );
};
