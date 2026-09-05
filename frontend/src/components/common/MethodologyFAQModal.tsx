import React, { useState } from 'react';
import { X, ChevronDown, ChevronUp, BookOpen, ShieldCheck } from 'lucide-react';

interface MethodologyFAQModalProps {
  isOpen: boolean;
  onClose: () => void;
}

interface FAQItem {
  id: string;
  question: string;
  answer: string;
}

const FAQ_ITEMS: FAQItem[] = [
  {
    id: 'q1',
    question: 'What does this platform do?',
    answer:
      'The MPLADS Risk Intelligence platform is an institutional decision-support system analyzing authorized MPLADS data. It assists administrative officers in identifying works that require human verification first. We are not replacing eSAKSHI. We are making eSAKSHI intelligent.',
  },
  {
    id: 'q2',
    question: 'Does it detect fraud?',
    answer:
      'No. The system does not determine fraud or wrongdoing. It detects statistical anomalies, process delays, and documentation gaps to prioritize human review. An AI observation is not proof of wrongdoing.',
  },
  {
    id: 'q3',
    question: 'How does the AI help?',
    answer:
      'The platform uses unsupervised Isolation Forest models to flag unusual patterns compared to peer works in similar cohorts. The AI helps decide where officers should look first; human officers make all final decisions.',
  },
  {
    id: 'q4',
    question: 'What does the priority score mean?',
    answer:
      'The priority score (0–100) is a triage metric combining five risk dimensions: Financial (25%), Compliance (20%), Operational (20%), Relationship (15%), and Evidence (20%). Higher scores indicate greater need for administrative review.',
  },
  {
    id: 'q5',
    question: 'Why does record coverage matter?',
    answer:
      'Coverage measures the percentage of expected source stages recorded in the system (20% to 100%). Low coverage indicates missing public records or data gaps, not low risk.',
  },
  {
    id: 'q6',
    question: 'What happens after a work is flagged?',
    answer:
      'Flagged works appear in the officer Work Queue. Officers review disaggregated findings, examine source documentation in eSAKSHI, request agency clarification, or order targeted field inspection.',
  },
  {
    id: 'q7',
    question: 'How are related findings handled?',
    answer:
      'When multiple findings stem from the same underlying issue, the platform applies graph-based corroboration discounting. The primary anchor finding retains full weight (1.00×), while corroborating signals receive 0.50× to prevent double-counting.',
  },
];

export const MethodologyFAQModal: React.FC<MethodologyFAQModalProps> = ({ isOpen, onClose }) => {
  const [openItems, setOpenItems] = useState<Record<string, boolean>>({});

  if (!isOpen) return null;

  const toggleItem = (id: string) => {
    setOpenItems((prev) => ({
      ...prev,
      [id]: !prev[id],
    }));
  };

  const expandAll = () => {
    const all: Record<string, boolean> = {};
    FAQ_ITEMS.forEach((item) => {
      all[item.id] = true;
    });
    setOpenItems(all);
  };

  const collapseAll = () => {
    setOpenItems({});
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center pt-14 pb-8 px-4 bg-slate-900/40 backdrop-blur-xs overflow-y-auto"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Methodology and Frequently Asked Questions"
    >
      <div
        className="w-full max-w-3xl bg-white border border-slate-200 rounded-xl shadow-2xl overflow-hidden flex flex-col my-auto"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Modal Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 bg-slate-50/70">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-sky-50 border border-sky-200 flex items-center justify-center text-sky-700 shadow-xs">
              <BookOpen size={18} aria-hidden="true" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">
                Methodology &amp; Frequently Asked Questions
              </h2>
              <p className="text-xs text-slate-500">
                Understanding risk scores, data coverage, and institutional guidelines
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-slate-700 rounded-lg hover:bg-slate-200/60 transition-colors cursor-pointer"
            aria-label="Close FAQ dialog"
          >
            <X size={18} />
          </button>
        </div>

        {/* Global Controls & Notice */}
        <div className="px-6 py-3 border-b border-slate-100 bg-sky-50/40 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
          <div className="flex items-center gap-2 text-sky-900 font-medium">
            <ShieldCheck size={16} className="text-sky-700 shrink-0" aria-hidden="true" />
            <span>Core Principle: We are not replacing eSAKSHI. We are making eSAKSHI intelligent.</span>
          </div>
          <div className="flex items-center gap-2 self-end sm:self-auto shrink-0">
            <button
              type="button"
              onClick={expandAll}
              className="text-xs text-sky-700 hover:text-sky-900 font-medium hover:underline cursor-pointer"
            >
              Expand All
            </button>
            <span className="text-slate-300">|</span>
            <button
              type="button"
              onClick={collapseAll}
              className="text-xs text-slate-500 hover:text-slate-800 font-medium hover:underline cursor-pointer"
            >
              Collapse All
            </button>
          </div>
        </div>

        {/* Accordion List */}
        <div className="divide-y divide-slate-100 max-h-[65vh] overflow-y-auto px-6 py-2">
          {FAQ_ITEMS.map((item) => {
            const isOpen = !!openItems[item.id];
            return (
              <div key={item.id} className="py-3">
                <button
                  type="button"
                  onClick={() => toggleItem(item.id)}
                  className="w-full flex items-center justify-between text-left gap-4 py-1 group cursor-pointer focus:outline-hidden"
                  aria-expanded={isOpen}
                >
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-semibold text-[#17212B] group-hover:text-[#0B3D62] transition-colors">
                      {item.question}
                    </span>
                  </div>
                  <div className="text-slate-400 group-hover:text-slate-600 shrink-0">
                    {isOpen ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
                  </div>
                </button>

                {isOpen && (
                  <div className="mt-2.5 pl-1 pr-4 text-xs leading-relaxed text-slate-600 bg-slate-50/60 p-3 rounded-lg border border-slate-100">
                    <p>{item.answer}</p>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* Modal Footer */}
        <div className="px-6 py-3 border-t border-slate-200 bg-slate-50 flex items-center justify-between text-xs text-slate-500">
          <span>Official Decision-Support Reference (SIH 2026)</span>
          <button
            type="button"
            onClick={onClose}
            className="px-3 py-1.5 rounded-lg bg-slate-900 text-white hover:bg-slate-800 font-medium text-xs transition-colors cursor-pointer"
          >
            Close FAQ
          </button>
        </div>
      </div>
    </div>
  );
};
