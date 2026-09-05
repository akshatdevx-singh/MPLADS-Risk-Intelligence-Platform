import React from 'react';
import { Link } from 'react-router-dom';
import { Clock, ArrowRight } from 'lucide-react';

export const OngoingWorksCard: React.FC = () => {
  return (
    <div className="p-5 rounded-xl border border-[#BCE1F9] bg-[#F4F9FD] shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div className="flex items-start sm:items-center gap-3.5">
        <div className="p-2.5 rounded-lg bg-[#EAF4FB] border border-[#BCE1F9] text-[#0B3D62] shrink-0">
          <Clock size={22} aria-hidden="true" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-[#0B3D62]">
              Early Warning Workflow
            </span>
            <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-[#0B3D62] text-white">
              88.5% of Corpus
            </span>
          </div>
          <div className="flex items-baseline gap-2 mt-0.5">
            <span className="text-2xl sm:text-3xl font-bold text-[#17212B] font-sans tracking-tight">
              23,081
            </span>
            <span className="text-sm font-semibold text-[#17212B]">Ongoing Works</span>
            <span className="text-xs text-[#5F7183] hidden md:inline">
              — Active in-progress works (Physical Inspection, Vendor Identification, Sanction)
            </span>
          </div>
        </div>
      </div>

      <Link
        to="/works?source_completed=false"
        className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#0B3D62] hover:bg-[#082A45] text-white text-xs font-semibold transition-colors shadow-xs shrink-0 self-start sm:self-auto"
      >
        <span>View ongoing works</span>
        <ArrowRight size={14} />
      </Link>
    </div>
  );
};
