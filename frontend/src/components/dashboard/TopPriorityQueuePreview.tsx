import React from 'react';
import { Link } from 'react-router-dom';
import { useWorks } from '../../api/queries';
import { PriorityBadge } from '../common/PriorityBadge';
import { CoverageBadge } from '../common/CoverageBadge';
import { EvidenceStrengthBadge } from '../common/EvidenceStrengthBadge';
import { MLObservationBadge } from '../common/MLObservationBadge';
import { RecommendedActionBadge } from '../common/RecommendedActionBadge';
import { ArrowRight, Loader2, AlertOctagon } from 'lucide-react';

export const TopPriorityQueuePreview: React.FC = () => {
  const { data, isLoading, isError } = useWorks({
    priority_band: 'SERIOUS',
    sort_by: 'priority_desc',
    page: 1,
    page_size: 5,
  });

  const works = data?.items || [];

  return (
    <div className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-5">
        <div>
          <div className="flex items-center gap-2">
            <AlertOctagon size={18} className="text-[#DC2626]" aria-hidden="true" />
            <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
              Top Priority Works
            </h2>
          </div>
          <p className="text-sm text-[#5F7183] mt-0.5">
            Works identified for closer administrative review based on composite signal evidence.
          </p>
        </div>
        <Link
          to="/works?priority_band=SERIOUS"
          className="text-xs font-semibold text-[#1268A8] hover:text-[#0B3D62] transition-colors flex items-center gap-1 self-start sm:self-auto"
        >
          <span>View all {data?.total?.toLocaleString() ?? 331} serious priority works</span>
          <ArrowRight size={13} />
        </Link>
      </div>

      {isLoading ? (
        <div className="py-8 flex items-center justify-center text-[#5F7183] text-sm gap-2">
          <Loader2 size={16} className="animate-spin text-[#1268A8]" />
          <span>Loading top priority works...</span>
        </div>
      ) : isError ? (
        <div className="py-6 text-center text-sm text-[#5F7183]">
          Unable to load top priority queue preview.
        </div>
      ) : works.length === 0 ? (
        <div className="py-6 text-center text-sm text-[#5F7183]">
          No works currently in serious priority status.
        </div>
      ) : (
        <div className="overflow-x-auto -mx-6 px-6">
          <table className="w-full text-left text-sm border-collapse">
            <thead>
              <tr className="border-b border-[#D7E1EA] text-xs font-semibold text-[#5F7183] bg-[#F4F7FA]">
                <th className="py-3 px-3">Priority Score</th>
                <th className="py-3 px-3">Work ID &amp; Location</th>
                <th className="py-3 px-3">MP / Constituency</th>
                <th className="py-3 px-3">Record Coverage</th>
                <th className="py-3 px-3">Supporting Evidence</th>
                <th className="py-3 px-3">AI Observation</th>
                <th className="py-3 px-3">Recommended Next Step</th>
                <th className="py-3 px-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#EAF0F6]">
              {works.map((item) => (
                <tr
                  key={item.work_id}
                  className="hover:bg-[#F4F7FA] transition-colors group"
                >
                  <td className="py-3.5 px-3 whitespace-nowrap">
                    <PriorityBadge
                      band={item.priority_band}
                      size="sm"
                      showScore={item.overall_priority}
                    />
                  </td>
                  <td className="py-3.5 px-3">
                    <Link
                      to={`/works/${encodeURIComponent(item.work_id)}`}
                      className="font-medium text-sm text-[#1268A8] hover:text-[#0B3D62] hover:underline block"
                    >
                      {item.work_id}
                    </Link>
                    {item.work_description && (
                      <span className="text-xs text-[#5F7183] line-clamp-1 max-w-xs mt-0.5 block">
                        {item.work_description}
                      </span>
                    )}
                  </td>
                  <td className="py-3.5 px-3">
                    <span className="text-[#17212B] font-medium block">
                      {item.mp_name || 'N/A'}
                    </span>
                    <span className="text-xs text-[#5F7183] block">
                      {item.constituency ? `${item.constituency}, ` : ''}{item.state || 'N/A'}
                    </span>
                  </td>
                  <td className="py-3.5 px-3 whitespace-nowrap">
                    <CoverageBadge coveragePct={item.data_coverage_pct} size="sm" />
                  </td>
                  <td className="py-3.5 px-3 whitespace-nowrap">
                    <EvidenceStrengthBadge strength={item.evidence_strength} size="sm" />
                  </td>
                  <td className="py-3.5 px-3 whitespace-nowrap">
                    <MLObservationBadge present={item.ml_observation_present} size="sm" />
                  </td>
                  <td className="py-3.5 px-3 max-w-xs">
                    <RecommendedActionBadge action={item.recommended_action} size="sm" />
                  </td>
                  <td className="py-3.5 px-3 text-right whitespace-nowrap">
                    <Link
                      to={`/works/${encodeURIComponent(item.work_id)}`}
                      className="inline-flex items-center gap-1 text-xs font-semibold text-[#1268A8] hover:text-[#0B3D62] group-hover:underline"
                    >
                      <span>Review</span>
                      <ArrowRight size={12} />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
