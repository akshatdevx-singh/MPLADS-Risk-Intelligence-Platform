import React, { useState } from 'react';
import type { CategorizedSignalsResponse, SignalDetail } from '../../api/types';
import { Cpu, ShieldCheck, Info, FileQuestion } from 'lucide-react';

interface CategorizedSignalsListProps {
  signalsData: CategorizedSignalsResponse;
}

export const CategorizedSignalsList: React.FC<CategorizedSignalsListProps> = ({
  signalsData,
}) => {
  const [activeTab, setActiveTab] = useState<'deterministic' | 'ml' | 'data_gap' | 'info'>(
    signalsData.ml_statistical_observations.length > 0 ? 'deterministic' : 'deterministic'
  );

  const tabs = [
    {
      id: 'deterministic' as const,
      label: 'Rule-based Findings',
      count: signalsData.deterministic_signals.length,
      icon: ShieldCheck,
      color: 'text-sky-600',
    },
    {
      id: 'ml' as const,
      label: 'AI Observations',
      count: signalsData.ml_statistical_observations.length,
      icon: Cpu,
      color: 'text-[#0B3D62]',
    },
    {
      id: 'data_gap' as const,
      label: 'Documentation Gaps',
      count: signalsData.data_gap_signals.length,
      icon: FileQuestion,
      color: 'text-[#5F7183]',
    },
    {
      id: 'info' as const,
      label: 'Informational Notes',
      count: signalsData.informational_observations.length,
      icon: Info,
      color: 'text-[#5F7183]',
    },
  ];

  const currentSignals = {
    deterministic: signalsData.deterministic_signals,
    ml: signalsData.ml_statistical_observations,
    data_gap: signalsData.data_gap_signals,
    info: signalsData.informational_observations,
  }[activeTab];

  const renderSeverityBadge = (sev: string) => {
    const s = (sev || 'LOW').toUpperCase();
    let classes = 'bg-[#F4F7FA] text-[#5F7183] border-[#D7E1EA]';
    if (s === 'VERY_HIGH') classes = 'bg-rose-50 text-rose-800 border-rose-300 font-semibold';
    else if (s === 'HIGH') classes = 'bg-orange-50 text-orange-800 border-orange-200';
    else if (s === 'MEDIUM') classes = 'bg-amber-50 text-amber-800 border-amber-200';
    else if (s === 'INFO') classes = 'bg-[#F4F7FA] text-[#5F7183] border-[#D7E1EA]';

    return (
      <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold tracking-wide border ${classes}`}>
        {s}
      </span>
    );
  };

  return (
    <div className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-[#EAF0F6]">
        <div>
          <h2 className="text-base font-bold text-[#17212B] tracking-tight font-sans">
            Disaggregated Signals &amp; Observations ({signalsData.total_signals} Total)
          </h2>
          <p className="text-xs text-[#5F7183] mt-0.5">
            Clear separation between deterministic rules, unsupervised AI observations, and neutral documentation gaps
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors shrink-0 cursor-pointer ${
                isActive
                  ? 'bg-[#0B3D62] text-white border border-[#0B3D62] shadow-xs'
                  : 'bg-[#F4F7FA] text-[#5F7183] hover:bg-[#EAF4FB] hover:text-[#0B3D62] border border-[#D7E1EA]'
              }`}
            >
              <Icon size={14} className={isActive ? 'text-white' : tab.color} />
              <span>{tab.label}</span>
              <span className={`font-mono text-[11px] px-1.5 py-0.2 rounded ${
                isActive ? 'bg-[#082A45] text-white' : 'bg-white text-[#5F7183] border border-[#D7E1EA]'
              }`}>
                {tab.count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Tab Context Advisory Banner */}
      {activeTab === 'ml' && (
        <div className="p-3.5 rounded-lg border border-[#D7E1EA] bg-[#EAF4FB] text-xs text-[#0B3D62] leading-relaxed flex items-start gap-2.5">
          <Cpu size={16} className="text-[#0B3D62] shrink-0 mt-0.5" />
          <div className="space-y-0.5">
            <p className="font-bold text-[#082A45]">
              AI Observation — Statistical Anomaly Detection
            </p>
            <p className="text-[#17212B]">
              The statistical model found this work unusual within its comparison group. An AI observation is not proof of wrongdoing; it serves to prioritize human verification.
            </p>
          </div>
        </div>
      )}

      {activeTab === 'data_gap' && (
        <div className="p-3 rounded-lg border border-slate-200 bg-slate-50 text-xs text-slate-600 leading-relaxed flex items-start gap-2.5">
          <FileQuestion size={16} className="text-slate-500 shrink-0 mt-0.5" />
          <div>
            <span className="font-semibold text-slate-800">Neutral Documentation Gap Notice:</span>{' '}
            Missing images, descriptions, or administrative records reflect incomplete public documentation. They do not constitute findings of wrongdoing by themselves.
          </div>
        </div>
      )}

      {/* Signals List */}
      {currentSignals.length === 0 ? (
        <div className="py-8 text-center text-xs font-mono text-slate-400 bg-slate-50 rounded-lg border border-slate-100">
          No signals present in this category for this work.
        </div>
      ) : (
        <div className="space-y-3">
          {currentSignals.map((sig: SignalDetail) => (
            <div
              key={sig.signal_id}
              className="p-4 rounded-lg border border-slate-200 bg-slate-50/60 space-y-2.5"
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div className="flex items-center gap-2 flex-wrap">
                  <span className="font-mono text-xs font-bold text-slate-900">
                    {sig.signal_type}
                  </span>
                  <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-white border border-slate-200 text-slate-600">
                    Category: {sig.category}
                  </span>
                  {renderSeverityBadge(sig.severity)}
                </div>

                <div className="text-[11px] font-mono text-slate-500">
                  Provenance: {sig.provenance}
                </div>
              </div>

              {/* Explanation */}
              <p className="text-xs text-slate-700 leading-relaxed">
                {sig.explanation}
              </p>

              {/* Values & Benchmarks */}
              <div className="pt-2 border-t border-slate-200 grid grid-cols-1 sm:grid-cols-3 gap-2 text-[11px] font-mono text-slate-600">
                <div>
                  <span className="text-slate-500">Observed Value: </span>
                  <span className="text-slate-900 font-semibold">
                    {sig.observed_value != null ? String(sig.observed_value) : 'N/A'}
                  </span>
                </div>

                {sig.benchmark_value != null && (
                  <div>
                    <span className="text-slate-500">Peer Benchmark: </span>
                    <span className="text-sky-700 font-medium">
                      {String(sig.benchmark_value)}
                    </span>
                  </div>
                )}

                {sig.threshold != null && (
                  <div>
                    <span className="text-slate-500">Threshold: </span>
                    <span className="text-amber-700 font-medium">
                      {String(sig.threshold)}
                    </span>
                  </div>
                )}
              </div>

              {/* Source Fields */}
              {sig.source_fields && sig.source_fields.length > 0 && (
                <div className="text-[11px] font-mono text-slate-500 pt-1">
                  <span>Underlying Fields: </span>
                  <span className="text-slate-700 font-medium">
                    {sig.source_fields.join(', ')}
                  </span>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
