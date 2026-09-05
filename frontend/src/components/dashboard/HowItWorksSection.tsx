import React from 'react';

export const HowItWorksSection: React.FC = () => {
  const steps = [
    {
      num: '01',
      title: 'Source data',
      desc: 'Authorized MPLADS and eSAKSHI administrative exports.',
    },
    {
      num: '02',
      title: 'Clean & link',
      desc: 'Connect records across stages using canonical work identifiers.',
    },
    {
      num: '03',
      title: 'Detect patterns',
      desc: 'Evaluate rule-based guidelines and unsupervised statistical models.',
    },
    {
      num: '04',
      title: 'Combine signals',
      desc: 'Fuse independent findings while discounting related corroborating signals.',
    },
    {
      num: '05',
      title: 'Prioritize review',
      desc: 'Provide district officers with clear, actionable verification recommendations.',
    },
  ];

  return (
    <section id="how-it-works" className="p-6 sm:p-8 rounded-xl border border-[#D7E1EA] bg-white shadow-xs">
      <div className="mb-6">
        <div className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0B3D62] mb-1">
          Methodology Overview
        </div>
        <h2 className="text-xl sm:text-2xl font-bold text-[#17212B] tracking-tight font-sans">
          How it works
        </h2>
        <p className="text-sm text-[#5F7183] mt-0.5">
          From multi-source data ingestion to actionable verification queue in five transparent steps.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        {steps.map((step, idx) => (
          <div
            key={idx}
            className="p-4 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA] flex flex-col justify-between relative"
          >
            <div>
              <div className="text-2xl font-bold text-[#0B3D62] font-mono tracking-tight mb-2">
                {step.num}
              </div>
              <h3 className="text-sm font-bold text-[#17212B] mb-1.5">
                {step.title}
              </h3>
              <p className="text-xs text-[#5F7183] leading-relaxed">
                {step.desc}
              </p>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};
