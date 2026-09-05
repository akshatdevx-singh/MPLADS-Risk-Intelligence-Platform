import React from 'react';
import { Link } from 'react-router-dom';
import type { WorkListItem } from '../../api/types';
import { PriorityBadge } from '../common/PriorityBadge';
import { CoverageBadge } from '../common/CoverageBadge';
import { ArrowRight, Sparkles } from 'lucide-react';

interface WorkTableProps {
  items: WorkListItem[];
}

function getWhyFlaggedSummary(work: WorkListItem): { text: string; hasAi: boolean } {
  const flags: string[] = [];

  const hasFinancial = (work.financial_score ?? 0) > 40;
  const hasCompliance = (work.compliance_score ?? 0) > 40;
  const hasOperational = (work.operational_score ?? 0) > 40;
  const hasRelationship = (work.relationship_score ?? 0) > 40;
  const hasAi = !!work.ml_observation_present;

  if (hasFinancial) flags.push('Cost');
  if (hasCompliance) flags.push('Timeline');
  if (hasOperational) flags.push('Activity');
  if (hasRelationship) flags.push('Relationship');

  if (flags.length >= 2) {
    const summary = `${flags[0]} + ${flags[1].toLowerCase()}`;
    return { text: hasAi ? `${summary} (AI flagged)` : summary, hasAi };
  } else if (flags.length === 1) {
    const summary = flags[0] === 'Cost' ? 'Cost pattern' : flags[0] === 'Timeline' ? 'Timeline delay' : `${flags[0]} signal`;
    return { text: hasAi ? `${summary} + AI observation` : summary, hasAi };
  } else if (hasAi) {
    return { text: 'AI observation', hasAi: true };
  }

  if (work.priority_band === 'SERIOUS' || work.priority_band === 'HIGH') {
    return { text: 'Multiple risk factors', hasAi: false };
  }

  return { text: 'Routine monitoring', hasAi: false };
}

export const WorkTable: React.FC<WorkTableProps> = ({ items }) => {
  if (items.length === 0) {
    return null;
  }

  return (
    <div className="w-full overflow-hidden rounded-xl border border-[#D7E1EA] bg-white shadow-xs">
      {/* Desktop & Tablet Table View */}
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full text-left text-sm border-collapse">
          <thead>
            <tr className="border-b border-[#D7E1EA] bg-[#F4F7FA] text-xs font-semibold uppercase text-[#5F7183] tracking-wider">
              <th scope="col" className="py-3.5 px-4">Priority</th>
              <th scope="col" className="py-3.5 px-4">Work</th>
              <th scope="col" className="py-3.5 px-4">Location</th>
              <th scope="col" className="py-3.5 px-4">Why Flagged</th>
              <th scope="col" className="py-3.5 px-4 text-center">Coverage</th>
              <th scope="col" className="py-3.5 px-4">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[#EAF0F6]">
            {items.map((work) => {
              const profileUrl = `/works/${encodeURIComponent(work.work_id)}`;
              const flagged = getWhyFlaggedSummary(work);

              return (
                <tr
                  key={work.work_id}
                  className="hover:bg-[#F4F7FA] transition-colors group"
                >
                  {/* Priority & Score */}
                  <td className="py-3.5 px-4 whitespace-nowrap">
                    <PriorityBadge
                      band={work.priority_band}
                      showScore={work.overall_priority}
                      size="sm"
                    />
                  </td>

                  {/* Work ID & Description */}
                  <td className="py-3.5 px-4 max-w-xs">
                    <Link
                      to={profileUrl}
                      className="font-medium text-sm text-[#1268A8] hover:text-[#0B3D62] hover:underline block truncate"
                      title={work.work_id}
                    >
                      {work.work_id}
                    </Link>
                    {work.work_description && (
                      <p className="text-xs text-[#5F7183] truncate mt-0.5" title={work.work_description}>
                        {work.work_description}
                      </p>
                    )}
                  </td>

                  {/* Location & MP */}
                  <td className="py-3.5 px-4 max-w-[200px]">
                    <span className="text-[#17212B] font-medium block truncate">
                      {work.constituency ? `${work.constituency}, ` : ''}{work.state || 'N/A'}
                    </span>
                    <span className="text-xs text-[#5F7183] block truncate">
                      MP: {work.mp_name || 'N/A'}
                    </span>
                  </td>

                  {/* Why Flagged (Concise Summary) */}
                  <td className="py-3.5 px-4 whitespace-nowrap">
                    <div className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-[#F4F7FA] border border-[#D7E1EA] text-xs text-[#17212B] font-medium">
                      {flagged.hasAi && (
                        <Sparkles size={12} className="text-[#1268A8] shrink-0" aria-hidden="true" />
                      )}
                      <span>{flagged.text}</span>
                    </div>
                  </td>

                  {/* Coverage */}
                  <td className="py-3.5 px-4 text-center whitespace-nowrap">
                    <CoverageBadge coveragePct={work.data_coverage_pct} size="sm" />
                  </td>

                  {/* Recommended Next Step & Inspect Link */}
                  <td className="py-3.5 px-4">
                    <div className="flex items-center justify-between gap-3">
                      <span className="text-xs text-[#5F7183] max-w-[200px] truncate" title={work.recommended_action}>
                        {work.recommended_action}
                      </span>
                      <Link
                        to={profileUrl}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-[#1268A8] hover:text-[#0B3D62] shrink-0 group-hover:underline"
                      >
                        <span>Inspect</span>
                        <ArrowRight size={13} />
                      </Link>
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Mobile Card List View */}
      <div className="md:hidden divide-y divide-[#EAF0F6]">
        {items.map((work) => {
          const profileUrl = `/works/${encodeURIComponent(work.work_id)}`;
          const flagged = getWhyFlaggedSummary(work);

          return (
            <div key={work.work_id} className="p-4 space-y-3 bg-white">
              <div className="flex items-center justify-between gap-2">
                <PriorityBadge
                  band={work.priority_band}
                  showScore={work.overall_priority}
                  size="sm"
                />
                <CoverageBadge coveragePct={work.data_coverage_pct} size="sm" />
              </div>

              <div>
                <Link
                  to={profileUrl}
                  className="font-medium text-sm text-[#1268A8] hover:underline block"
                >
                  {work.work_id}
                </Link>
                {work.work_description && (
                  <p className="text-xs text-[#5F7183] line-clamp-2 mt-1">
                    {work.work_description}
                  </p>
                )}
              </div>

              <div className="text-xs text-[#5F7183] space-y-1">
                <div>
                  <span className="font-medium text-[#17212B]">Location: </span>
                  {work.constituency ? `${work.constituency}, ` : ''}{work.state || 'N/A'}
                </div>
                <div>
                  <span className="font-medium text-[#17212B]">MP: </span>
                  {work.mp_name || 'N/A'}
                </div>
                <div>
                  <span className="font-medium text-[#17212B]">Why Flagged: </span>
                  <span className="text-[#1268A8] font-semibold">{flagged.text}</span>
                </div>
              </div>

              <div className="pt-2.5 border-t border-[#EAF0F6] flex items-center justify-between gap-2">
                <span className="text-xs text-[#5F7183] truncate max-w-[200px]">
                  {work.recommended_action}
                </span>
                <Link
                  to={profileUrl}
                  className="inline-flex items-center gap-1 text-xs font-semibold text-[#1268A8]"
                >
                  <span>Inspect</span>
                  <ArrowRight size={13} />
                </Link>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
