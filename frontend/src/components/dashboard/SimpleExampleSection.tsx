import React from 'react';
import { Search, HelpCircle, CheckCircle, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';

export const SimpleExampleSection: React.FC = () => {
  return (
    <section className="rounded-xl border border-[#D7E1EA] bg-white overflow-hidden shadow-xs">
      <div className="grid grid-cols-1 lg:grid-cols-12">
        {/* Left Side: Photography */}
        <div className="lg:col-span-5 h-64 lg:h-auto min-h-[260px] relative bg-[#F4F7FA] overflow-hidden border-b lg:border-b-0 lg:border-r border-[#D7E1EA]">
          <img
            src="/assets/mplads-work.jpg"
            alt="MPLADS Community Work Site"
            className="w-full h-full object-cover object-center"
            loading="lazy"
          />
          <div className="absolute bottom-3 left-3 bg-[#082A45]/90 text-white text-xs px-3 py-1.5 rounded-md backdrop-blur-xs font-medium">
            Representative Community Asset
          </div>
        </div>

        {/* Right Side: Simple Flow for Judges */}
        <div className="lg:col-span-7 p-6 sm:p-8 flex flex-col justify-between">
          <div>
            <div className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0B3D62] mb-1">
              Case In Point
            </div>
            <h2 className="text-xl sm:text-2xl font-bold text-[#17212B] tracking-tight font-sans mb-3">
              A simple example
            </h2>
            <p className="text-sm text-[#5F7183] leading-relaxed mb-5">
              Suppose a community project is sanctioned. When analyzed against peer cohorts, available records reveal:
            </p>

            {/* 3 Observations */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-5 text-xs">
              <div className="p-3 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA]">
                <div className="font-semibold text-[#17212B] mb-1">Cost Pattern</div>
                <div className="text-[#5F7183]">Significantly higher than peer average in district</div>
              </div>
              <div className="p-3 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA]">
                <div className="font-semibold text-[#17212B] mb-1">Timeline Delay</div>
                <div className="text-[#5F7183]">Prolonged gap between sanction and initial work</div>
              </div>
              <div className="p-3 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA]">
                <div className="font-semibold text-[#17212B] mb-1">Inactivity</div>
                <div className="text-[#5F7183]">No updated milestone reports logged for 180+ days</div>
              </div>
            </div>

            {/* Visual Flow: DETECT -> EXPLAIN -> VERIFY */}
            <div className="flex flex-col sm:flex-row items-center justify-between gap-3 p-3.5 rounded-lg bg-[#EAF4FB] border border-[#D7E1EA] mb-4 text-xs font-medium text-[#0B3D62]">
              <div className="flex items-center gap-2">
                <Search size={16} className="text-[#1268A8]" />
                <span>1. DETECT Pattern</span>
              </div>
              <ArrowRight size={14} className="text-[#1268A8] hidden sm:inline" />
              <div className="flex items-center gap-2">
                <HelpCircle size={16} className="text-[#1268A8]" />
                <span>2. EXPLAIN Evidence</span>
              </div>
              <ArrowRight size={14} className="text-[#1268A8] hidden sm:inline" />
              <div className="flex items-center gap-2">
                <CheckCircle size={16} className="text-[#1268A8]" />
                <span>3. VERIFY by Officer</span>
              </div>
            </div>
          </div>

          {/* Explicit Institutional Negation Disclaimer */}
          <div className="pt-4 border-t border-[#EAF0F6] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="text-xs text-[#17212B] leading-relaxed">
              <span className="font-bold text-[#DC2626]">This does not mean fraud. </span>
              <span className="text-[#5F7183]">The platform prioritizes the record so officers can conduct targeted verification.</span>
            </div>

            <Link
              to="/works/WS/MP18058/2025-2026/161044"
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#1268A8] hover:text-[#0B3D62] shrink-0"
            >
              <span>View Demo Work Profile</span>
              <ArrowRight size={13} />
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
};
