import React from 'react';
import { ShieldCheck, AlertCircle, AlertTriangle, AlertOctagon, HelpCircle } from 'lucide-react';

export type PriorityBand = 'LOW' | 'MODERATE' | 'HIGH' | 'SERIOUS' | 'INSUFFICIENT_DATA' | string;

interface PriorityBadgeProps {
  band: PriorityBand;
  size?: 'sm' | 'md' | 'lg';
  showScore?: number | null;
  className?: string;
}

export const PriorityBadge: React.FC<PriorityBadgeProps> = ({
  band,
  size = 'md',
  showScore,
  className = '',
}) => {
  const normalized = (band || '').toUpperCase();

  let colorClasses = 'bg-slate-100 text-slate-800 border-slate-300';
  let Icon = HelpCircle;
  let label = normalized || 'UNKNOWN';

  switch (normalized) {
    case 'LOW':
      colorClasses = 'bg-emerald-50 text-emerald-800 border-emerald-200';
      Icon = ShieldCheck;
      label = 'LOW PRIORITY';
      break;
    case 'MODERATE':
      colorClasses = 'bg-amber-50 text-amber-800 border-amber-200';
      Icon = AlertCircle;
      label = 'MODERATE PRIORITY';
      break;
    case 'HIGH':
      colorClasses = 'bg-orange-50 text-orange-800 border-orange-200';
      Icon = AlertTriangle;
      label = 'HIGH PRIORITY';
      break;
    case 'SERIOUS':
      colorClasses = 'bg-rose-50 text-rose-800 border-rose-300 font-semibold';
      Icon = AlertOctagon;
      label = 'SERIOUS PRIORITY';
      break;
    case 'INSUFFICIENT_DATA':
      colorClasses = 'bg-slate-100 text-slate-600 border-slate-200';
      Icon = HelpCircle;
      label = 'INSUFFICIENT DATA';
      break;
  }

  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5 gap-1',
    md: 'text-xs px-2.5 py-1 gap-1.5 font-medium',
    lg: 'text-sm px-3.5 py-1.5 gap-2 font-semibold',
  }[size];

  const iconSizes = {
    sm: 12,
    md: 14,
    lg: 16,
  }[size];

  return (
    <span
      className={`inline-flex items-center rounded-md border tracking-wide font-mono ${colorClasses} ${sizeClasses} ${className}`}
      role="status"
      aria-label={`Overall verification priority: ${label}${showScore != null ? ` (score ${showScore})` : ''}`}
    >
      <Icon size={iconSizes} className="shrink-0" aria-hidden="true" />
      <span>{label}</span>
      {showScore != null && (
        <span className="opacity-75 font-normal ml-0.5 border-l border-current/20 pl-1.5">
          {showScore.toFixed(1)}
        </span>
      )}
    </span>
  );
};
