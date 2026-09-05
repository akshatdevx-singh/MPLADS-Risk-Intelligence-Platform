import React from 'react';
import { Layers } from 'lucide-react';

interface EvidenceStrengthBadgeProps {
  strength: 'NONE' | 'LIMITED' | 'MODERATE' | 'STRONG' | string;
  size?: 'sm' | 'md';
  showTooltip?: boolean;
}

export const EvidenceStrengthBadge: React.FC<EvidenceStrengthBadgeProps> = ({
  strength,
  size = 'md',
}) => {
  const norm = (strength || 'NONE').toUpperCase();

  const styles: Record<string, { bg: string; text: string; border: string; label: string }> = {
    NONE: {
      bg: 'bg-slate-100',
      text: 'text-slate-600',
      border: 'border-slate-200',
      label: 'NONE',
    },
    LIMITED: {
      bg: 'bg-sky-50',
      text: 'text-sky-800',
      border: 'border-sky-200',
      label: 'LIMITED',
    },
    MODERATE: {
      bg: 'bg-indigo-50',
      text: 'text-indigo-800',
      border: 'border-indigo-200',
      label: 'MODERATE',
    },
    STRONG: {
      bg: 'bg-blue-50',
      text: 'text-blue-900 font-semibold',
      border: 'border-blue-300',
      label: 'STRONG',
    },
  };

  const style = styles[norm] || styles.NONE;
  const sizeClass = size === 'sm' ? 'text-[11px] px-2 py-0.5' : 'text-xs px-2.5 py-1';

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded border font-mono tracking-wider ${style.bg} ${style.text} ${style.border} ${sizeClass}`}
      title="Evidence Strength reflects independent corroboration across signal families, not raw alert count."
    >
      <Layers size={12} className="opacity-70 shrink-0" aria-hidden="true" />
      <span>{style.label}</span>
    </span>
  );
};
