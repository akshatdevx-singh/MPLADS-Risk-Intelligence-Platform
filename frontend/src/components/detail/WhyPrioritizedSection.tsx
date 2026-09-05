import React from 'react';
import type { WorkRiskResponse, CategorizedSignalsResponse, SignalDetail } from '../../api/types';
import { IndianRupee, Clock, Activity, Cpu, ShieldAlert } from 'lucide-react';

interface WhyPrioritizedSectionProps {
  risk: WorkRiskResponse;
  signalsData?: CategorizedSignalsResponse | null;
}

export const WhyPrioritizedSection: React.FC<WhyPrioritizedSectionProps> = ({
  risk,
  signalsData,
}) => {
  const finDim = risk.dimensions?.Financial;
  const compDim = risk.dimensions?.Compliance;
  const opDim = risk.dimensions?.Operational;

  const hasFinancial = (finDim?.available && (finDim?.score ?? 0) > 0) ||
    risk.active_substantive_families?.some((f: string) => f.includes('COST') || f.includes('FINANCIAL') || f.includes('PEER_COST'));

  const hasCompliance = (compDim?.available && (compDim?.score ?? 0) > 0) ||
    risk.active_substantive_families?.some((f: string) => f.includes('DELAY') || f.includes('COMPLIANCE') || f.includes('SANCTION_DELAY'));

  const hasOperational = (opDim?.available && (opDim?.score ?? 0) > 0) ||
    risk.active_substantive_families?.some((f: string) => f.includes('ACTIVITY') || f.includes('OPERATIONAL') || f.includes('STAGNANT'));

  const hasML = risk.ml_observation_present ||
    (signalsData && signalsData.ml_statistical_observations.length > 0);

  const findingsList: {
    category: string;
    title: string;
    description: string;
    signalName?: string;
    dimensionScore?: number | null;
    weight: number;
    icon: React.FC<{ size?: number; className?: string }>;
    accentColor: string;
  }[] = [];

  if (hasFinancial) {
    const activeSig = signalsData?.deterministic_signals.find((s: SignalDetail) => s.category === 'Financial') ||
      risk.active_substantive_families?.find((f: string) => f.includes('COST') || f.includes('PEER_COST'));
    findingsList.push({
      category: 'Financial',
      title: 'Cost pattern is unusual compared with similar works.',
      description: 'The recorded financial sanction deviates significantly from median benchmarks established across comparable works.',
      signalName: typeof activeSig === 'string' ? activeSig : (activeSig?.signal_type || 'PEER_COST_DEVIATION'),
      dimensionScore: finDim?.score,
      weight: finDim?.weight ?? 25,
      icon: IndianRupee,
      accentColor: 'text-[#0B3D62]',
    });
  }

  if (hasCompliance) {
    const activeSig = signalsData?.deterministic_signals.find((s: SignalDetail) => s.category === 'Compliance') ||
      risk.active_substantive_families?.find((f: string) => f.includes('DELAY') || f.includes('SANCTION_DELAY'));
    findingsList.push({
      category: 'Compliance',
      title: 'Sanction timeline shows an unusual delay.',
      description: 'Timeline metrics indicate prolonged latency between administrative recommendation and formal sanction issuance.',
      signalName: typeof activeSig === 'string' ? activeSig : (activeSig?.signal_type || 'SANCTION_DELAY_OBSERVATION'),
      dimensionScore: compDim?.score,
      weight: compDim?.weight ?? 20,
      icon: Clock,
      accentColor: 'text-[#0B3D62]',
    });
  }

  if (hasOperational) {
    const activeSig = signalsData?.deterministic_signals.find((s: SignalDetail) => s.category === 'Operational') ||
      risk.active_substantive_families?.find((f: string) => f.includes('ACTIVITY') || f.includes('STAGNANT'));
    findingsList.push({
      category: 'Operational',
      title: 'Available records indicate prolonged inactivity.',
      description: 'Following administrative sanction, the work shows zero expenditure or physical progress records within normal reporting windows.',
      signalName: typeof activeSig === 'string' ? activeSig : (activeSig?.signal_type || 'SANCTIONED_WITHOUT_ACTIVITY'),
      dimensionScore: opDim?.score,
      weight: opDim?.weight ?? 20,
      icon: Activity,
      accentColor: 'text-[#0B3D62]',
    });
  }

  if (hasML) {
    findingsList.push({
      category: 'AI observation',
      title: 'The statistical model found this work unusual within its comparison group.',
      description: 'Unsupervised Isolation Forest model flagged this work as a statistical outlier across multi-dimensional feature cohorts.',
      signalName: 'ML_ANOMALY_SCORE',
      dimensionScore: null,
      weight: 0,
      icon: Cpu,
      accentColor: 'text-[#1268A8]',
    });
  }

  return (
    <section className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-[#EAF0F6]">
        <div>
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-[#B91C1C]" />
            <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
              Why this work was prioritized
            </h2>
          </div>
          <p className="text-sm text-[#5F7183] mt-0.5">
            Key analytical findings identified from authorized records requiring human verification.
          </p>
        </div>
        <div className="text-xs px-2.5 py-1 rounded bg-[#EAF4FB] text-[#0B3D62] border border-[#D7E1EA] font-medium self-start sm:self-auto">
          {findingsList.length} Core Finding{findingsList.length === 1 ? '' : 's'}
        </div>
      </div>

      {/* Findings Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {findingsList.map((item, idx) => {
          const Icon = item.icon;
          return (
            <div
              key={idx}
              className="p-4 rounded-xl border border-[#D7E1EA] bg-[#F4F7FA] flex flex-col justify-between space-y-3"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <div className="w-7 h-7 rounded-lg bg-white border border-[#D7E1EA] flex items-center justify-center text-[#0B3D62] shadow-2xs">
                      <Icon size={15} />
                    </div>
                    <span className="text-xs font-bold uppercase tracking-wider text-[#0B3D62]">
                      {item.category}
                    </span>
                  </div>
                  {item.weight > 0 ? (
                    <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-white text-[#5F7183] border border-[#D7E1EA]">
                      Weight: {item.weight}%
                    </span>
                  ) : (
                    <span className="text-[11px] font-semibold px-2 py-0.5 rounded bg-[#EAF4FB] text-[#0B3D62] border border-[#D7E1EA]">
                      AI Observation
                    </span>
                  )}
                </div>

                <h3 className="text-base font-bold text-[#17212B] leading-snug">
                  {item.title}
                </h3>

                <p className="text-xs text-[#5F7183] leading-relaxed">
                  {item.description}
                </p>
              </div>

              <div className="pt-2 border-t border-[#E2E8F0] flex items-center justify-between text-xs font-mono">
                <span className="text-[#5F7183] truncate">
                  Finding: <span className="text-[#0B3D62] font-semibold">{item.signalName}</span>
                </span>
                {item.dimensionScore != null && (
                  <span className="text-[#17212B] font-bold shrink-0">
                    Score: {item.dimensionScore.toFixed(0)}/100
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Conceptual Disclaimer Banner */}
      <div className="p-3.5 rounded-lg border border-[#D7E1EA] bg-[#F8FAFC] flex items-start gap-2.5 text-xs text-[#5F7183]">
        <ShieldAlert size={16} className="text-[#0B3D62] shrink-0 mt-0.5" />
        <div className="space-y-0.5 leading-relaxed">
          <p className="font-semibold text-[#17212B]">
            An AI observation is not proof of wrongdoing.
          </p>
          <p>
            Risk signals support human review. They do not establish fraud or wrongdoing. The system recommends human verification.
          </p>
        </div>
      </div>
    </section>
  );
};
