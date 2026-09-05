import React from 'react';
import type { LocalizedBenchmarkDetail } from '../../api/types';
import { MapPin, Layers, Info, CheckCircle2, AlertTriangle } from 'lucide-react';

interface LocalizedPeerBenchmarkCardProps {
  benchmark?: LocalizedBenchmarkDetail | null;
}

const formatLakh = (amount?: number | null): string => {
  if (amount == null) return 'N/A';
  const lakh = amount / 100000;
  return `₹${lakh.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })} Lakh`;
};

export const LocalizedPeerBenchmarkCard: React.FC<LocalizedPeerBenchmarkCardProps> = ({
  benchmark,
}) => {
  if (!benchmark) {
    return null;
  }

  const {
    district,
    work_category,
    comparable_works_count,
    peer_median,
    sanction_amount,
    cost_deviation_percentage,
    peer_level,
    state,
    state_peer_count,
    state_peer_median,
    state_cost_deviation_percentage,
  } = benchmark;

  const isDistrictLevel = peer_level === 'DISTRICT_CATEGORY';
  const isFallback = peer_level === 'STATE_CATEGORY_FALLBACK';
  const isInsufficient = peer_level === 'INSUFFICIENT_PEER_DATA';

  const benchmarkLabel = isDistrictLevel
    ? 'District + Work Category'
    : isFallback
    ? 'State + Work Category (Fallback)'
    : 'Insufficient Peer Data (< 5)';

  return (
    <div className="rounded-xl border border-[#D7E1EA] bg-white p-5 shadow-xs space-y-4">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-[#E2E8F0]">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-[#EAF4FB] border border-[#B9DCF5] flex items-center justify-center text-[#0B3D62] shrink-0">
            <MapPin size={17} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold text-[#17212B]">
                Localized Peer Benchmark
              </h3>
              <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-indigo-50 text-indigo-700 border border-indigo-200 uppercase tracking-wide">
                Phase 2 Demonstration
              </span>
            </div>
            <p className="text-xs text-[#5F7183] mt-0.5">
              Administrative district-level cost comparison evaluated in parallel.
            </p>
          </div>
        </div>

        <div className="text-xs text-amber-800 bg-amber-50 border border-amber-200 px-2.5 py-1 rounded-md font-medium self-start sm:self-auto flex items-center gap-1.5">
          <Info size={13} className="shrink-0 text-amber-600" />
          <span>Does not affect current Priority Score</span>
        </div>
      </div>

      {/* Side-by-Side Methodology Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
        {/* CURRENT MVP BENCHMARK */}
        <div className="p-3.5 rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] space-y-2.5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-[#5F7183] uppercase tracking-wider">
              Current Benchmark (State-Level)
            </span>
            <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-slate-200 text-slate-700">
              Active in Score
            </span>
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-[#5F7183] block">State Cohort:</span>
              <span className="font-semibold text-[#17212B]">{state || 'N/A'}</span>
            </div>
            <div>
              <span className="text-[#5F7183] block">State Peers (N):</span>
              <span className="font-semibold text-[#17212B]">{state_peer_count ?? 'N/A'} works</span>
            </div>
            <div>
              <span className="text-[#5F7183] block">Statewide Median:</span>
              <span className="font-semibold text-[#17212B]">{formatLakh(state_peer_median)}</span>
            </div>
            <div>
              <span className="text-[#5F7183] block">State Deviation:</span>
              <span className={`font-bold ${
                (state_cost_deviation_percentage ?? 0) > 100
                  ? 'text-rose-700'
                  : 'text-slate-800'
              }`}>
                {state_cost_deviation_percentage != null
                  ? `${state_cost_deviation_percentage > 0 ? '+' : ''}${state_cost_deviation_percentage.toFixed(1)}%`
                  : 'N/A'}
              </span>
            </div>
          </div>
        </div>

        {/* PHASE 2 LOCALIZED BENCHMARK */}
        <div className={`p-3.5 rounded-lg border space-y-2.5 ${
          isDistrictLevel
            ? 'border-indigo-200 bg-indigo-50/40'
            : 'border-[#E2E8F0] bg-[#F8FAFC]'
        }`}>
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-indigo-950 uppercase tracking-wider flex items-center gap-1">
              <Layers size={13} className="text-indigo-600" />
              Phase 2 Localized Benchmark
            </span>
            <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded border ${
              isDistrictLevel
                ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                : 'bg-amber-50 text-amber-800 border-amber-200'
            }`}>
              {isDistrictLevel ? 'District Matched' : 'Fallback'}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span className="text-[#5F7183] block">Administrative District:</span>
              <span className="font-bold text-[#17212B]">{district || 'UNKNOWN'}</span>
            </div>
            <div>
              <span className="text-[#5F7183] block">Comparable Works (N):</span>
              <span className="font-bold text-[#17212B]">{comparable_works_count ?? 0} works</span>
            </div>
            <div>
              <span className="text-[#5F7183] block">Local Median Cost:</span>
              <span className="font-bold text-[#0B3D62]">{formatLakh(peer_median)}</span>
            </div>
            <div>
              <span className="text-[#5F7183] block">Local Cost Deviation:</span>
              <span className={`font-bold ${
                (cost_deviation_percentage ?? 0) > 100
                  ? 'text-rose-700'
                  : (cost_deviation_percentage ?? 0) <= 40
                  ? 'text-emerald-700'
                  : 'text-[#17212B]'
              }`}>
                {cost_deviation_percentage != null
                  ? `${cost_deviation_percentage > 0 ? '+' : ''}${cost_deviation_percentage.toFixed(1)}%`
                  : 'N/A'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Summary Row */}
      <div className="p-2.5 rounded-lg bg-[#F4F7FA] border border-[#D7E1EA] flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-2">
          <span className="text-[#5F7183]">This Work Sanction Amount:</span>
          <span className="font-bold text-[#17212B]">{formatLakh(sanction_amount)}</span>
          <span className="text-slate-300">|</span>
          <span className="text-[#5F7183]">Category:</span>
          <span className="font-medium text-[#17212B]">{work_category || 'Normal/Others'}</span>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-[#5F7183]">Benchmark Rule Applied:</span>
          <span className="font-semibold text-[#0B3D62]">{benchmarkLabel}</span>
        </div>
      </div>

      {/* Comparative Context Note */}
      {isDistrictLevel && state_cost_deviation_percentage != null && cost_deviation_percentage != null && (
        <div className="text-xs text-[#5F7183] flex items-start gap-1.5 pt-1">
          {Math.abs(state_cost_deviation_percentage - cost_deviation_percentage) > 50 ? (
            <>
              <CheckCircle2 size={14} className="text-indigo-600 shrink-0 mt-0.5" />
              <span>
                <strong>Analytical Insight:</strong> Local district benchmarking adjusts for local tender baselines. Comparing to {comparable_works_count} district peers yields a deviation of <strong>{cost_deviation_percentage > 0 ? '+' : ''}{cost_deviation_percentage.toFixed(1)}%</strong> (vs. {state_cost_deviation_percentage > 0 ? '+' : ''}{state_cost_deviation_percentage.toFixed(1)}% statewide).
              </span>
            </>
          ) : (
            <>
              <CheckCircle2 size={14} className="text-slate-500 shrink-0 mt-0.5" />
              <span>
                <strong>Analytical Insight:</strong> District baseline is closely consistent with the statewide trend ({comparable_works_count} local peers).
              </span>
            </>
          )}
        </div>
      )}

      {isFallback && (
        <div className="text-xs text-amber-700 bg-amber-50/60 p-2 rounded border border-amber-200 flex items-center gap-1.5">
          <AlertTriangle size={13} className="shrink-0" />
          <span>Local district cohort had fewer than 5 comparable works. Safely fell back to State + Work Category benchmark.</span>
        </div>
      )}

      {isInsufficient && (
        <div className="text-xs text-slate-700 bg-slate-50 p-2 rounded border border-slate-200 flex items-center gap-1.5">
          <AlertTriangle size={13} className="shrink-0 text-slate-500" />
          <span>Insufficient peer works (N &lt; 5) in both district and state cohorts to establish a reliable cost benchmark.</span>
        </div>
      )}
    </div>
  );
};
