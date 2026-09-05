import React from 'react';
import { DollarSign, Clock, Wrench, Users, FileCheck } from 'lucide-react';

export const WhatWeCheck: React.FC = () => {
  const areas = [
    {
      name: 'Financial',
      weight: '25%',
      desc: 'Spending and cost patterns',
      icon: DollarSign,
      color: 'text-[#0B3D62]',
      bg: 'bg-[#EAF4FB]',
    },
    {
      name: 'Compliance',
      weight: '20%',
      desc: 'Timeline and process signals',
      icon: Clock,
      color: 'text-[#0B3D62]',
      bg: 'bg-[#EAF4FB]',
    },
    {
      name: 'Operational',
      weight: '20%',
      desc: 'Implementation activity',
      icon: Wrench,
      color: 'text-[#0B3D62]',
      bg: 'bg-[#EAF4FB]',
    },
    {
      name: 'Relationship',
      weight: '15%',
      desc: 'Repeated engagement patterns',
      icon: Users,
      color: 'text-[#0B3D62]',
      bg: 'bg-[#EAF4FB]',
    },
    {
      name: 'Evidence',
      weight: '20%',
      desc: 'Supporting records',
      icon: FileCheck,
      color: 'text-[#0B3D62]',
      bg: 'bg-[#EAF4FB]',
    },
  ];

  return (
    <section className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs">
      <div className="mb-4">
        <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
          What we check
        </h2>
        <p className="text-sm text-[#5F7183] mt-0.5">
          Five objective analytical dimensions evaluate each work against authorized peer benchmarks.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
        {areas.map((area, idx) => {
          const Icon = area.icon;
          return (
            <div
              key={idx}
              className="p-4 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA] flex flex-col justify-between"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-1.5">
                  <Icon size={14} className="text-[#0B3D62]" />
                  <span className="text-sm font-bold text-[#17212B]">{area.name}</span>
                </div>
                <span className="text-xs font-semibold px-1.5 py-0.5 rounded bg-white border border-[#D7E1EA] text-[#0B3D62]">
                  {area.weight}
                </span>
              </div>
              <p className="text-xs text-[#5F7183] leading-normal font-medium">
                {area.desc}
              </p>
            </div>
          );
        })}
      </div>
    </section>
  );
};
