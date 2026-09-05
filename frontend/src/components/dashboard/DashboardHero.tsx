import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen, ShieldCheck } from 'lucide-react';

export const DashboardHero: React.FC = () => {
  const scrollToHowItWorks = (e: React.MouseEvent) => {
    e.preventDefault();
    const el = document.getElementById('how-it-works');
    if (el) {
      el.scrollIntoView({ behavior: 'smooth' });
    }
  };

  return (
    <section className="rounded-2xl border border-[#D7E1EA] bg-white overflow-hidden shadow-xs">
      <div className="grid grid-cols-1 lg:grid-cols-12 items-center">
        {/* Left Column: Decision Support Narrative */}
        <div className="p-8 sm:p-10 lg:p-12 lg:col-span-7 flex flex-col justify-center">
          <div className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0B3D62] mb-3">
            <span className="w-2 h-2 rounded-full bg-[#1268A8]" />
            <span>MPLADS • Decision Support</span>
          </div>

          <h1 className="text-3xl sm:text-4xl lg:text-[40px] font-bold text-[#17212B] leading-tight font-sans tracking-tight mb-4">
            Find the works that need attention first.
          </h1>

          <p className="text-base sm:text-lg text-[#5F7183] leading-relaxed mb-6 max-w-xl">
            AI-assisted analysis of authorized MPLADS data to help officers prioritize human verification across 26,081 canonical records.
          </p>

          <div className="flex flex-wrap items-center gap-3 mb-6">
            <Link
              to="/works"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg bg-[#0B3D62] hover:bg-[#082A45] text-white text-sm font-semibold transition-colors shadow-xs"
            >
              <span>Open Work Queue</span>
              <ArrowRight size={16} />
            </Link>

            <a
              href="#how-it-works"
              onClick={scrollToHowItWorks}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-lg border border-[#D7E1EA] bg-white hover:bg-[#F4F7FA] text-[#17212B] text-sm font-medium transition-colors"
            >
              <BookOpen size={16} className="text-[#5F7183]" />
              <span>How it works</span>
            </a>
          </div>

          {/* Compact Trust Message */}
          <div className="pt-4 border-t border-[#EAF0F6] flex items-center gap-2 text-xs text-[#5F7183]">
            <ShieldCheck size={16} className="text-[#1268A8] shrink-0" />
            <span className="font-medium text-[#17212B]">
              We are not replacing eSAKSHI. We are making eSAKSHI intelligent.
            </span>
          </div>
        </div>

        {/* Right Column: Parliament Photograph */}
        <div className="lg:col-span-5 h-72 sm:h-80 lg:h-full min-h-[320px] relative border-t lg:border-t-0 lg:border-l border-[#D7E1EA] bg-[#F4F7FA] overflow-hidden">
          <img
            src="/assets/parliament-hero.jpg"
            alt="Parliament of India"
            className="w-full h-full object-cover object-center"
            loading="eager"
          />
          <div className="absolute inset-0 bg-[#0B3D62]/10 pointer-events-none" />
        </div>
      </div>
    </section>
  );
};
