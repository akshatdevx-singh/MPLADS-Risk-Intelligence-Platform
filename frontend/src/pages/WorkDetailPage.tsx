import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { useWorkRisk, useWorkSignals } from '../api/queries';
import { WorkIdentityHeader } from '../components/detail/WorkIdentityHeader';
import { PriorityScoreCard } from '../components/detail/PriorityScoreCard';
import { CoverageWarningBanner } from '../components/detail/CoverageWarningBanner';
import { DimensionCardsGrid } from '../components/detail/DimensionCardsGrid';
import { LocalizedPeerBenchmarkCard } from '../components/detail/LocalizedPeerBenchmarkCard';
import { WhyPrioritizedSection } from '../components/detail/WhyPrioritizedSection';
import { DependencyGraphVisualizer } from '../components/detail/DependencyGraphVisualizer';
import { CategorizedSignalsList } from '../components/detail/CategorizedSignalsList';
import { FutureOfficerReviewPanel } from '../components/detail/FutureOfficerReviewPanel';
import { LoadingState } from '../components/common/LoadingState';
import { ErrorState } from '../components/common/ErrorState';
import { ArrowLeft, RefreshCw } from 'lucide-react';

export const WorkDetailPage: React.FC = () => {
  const { workId: rawWorkId } = useParams<{ workId: string }>();
  const workId = rawWorkId ? decodeURIComponent(rawWorkId) : '';

  const {
    data: risk,
    isLoading: isRiskLoading,
    isError: isRiskError,
    error: riskError,
    refetch: refetchRisk,
  } = useWorkRisk(workId);

  const {
    data: signalsData,
    isLoading: isSignalsLoading,
    refetch: refetchSignals,
  } = useWorkSignals(workId);

  if (isRiskLoading || isSignalsLoading) {
    return <LoadingState message={`Fetching risk profile for work ${workId}...`} />;
  }

  if (isRiskError || !risk) {
    return (
      <div className="space-y-4">
        <Link
          to="/works"
          className="inline-flex items-center gap-1.5 text-xs text-slate-400 hover:text-slate-200 transition-colors"
        >
          <ArrowLeft size={14} />
          <span>Back to Work Queue</span>
        </Link>
        <ErrorState
          title="Work Profile Unavailable"
          message={
            riskError instanceof Error
              ? riskError.message
              : 'Could not load the risk profile for this work ID.'
          }
          onRetry={() => {
            refetchRisk();
            refetchSignals();
          }}
        />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Navigation Breadcrumb & Refresh Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 p-4 rounded-xl bg-white border border-slate-200 shadow-xs">
        <div className="flex items-center gap-3">
          <Link
            to="/works"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100 text-xs font-medium text-slate-700 hover:text-slate-900 transition-colors shadow-xs"
          >
            <ArrowLeft size={14} />
            <span>Back to Work Queue</span>
          </Link>
          <div className="h-4 w-px bg-slate-200 hidden sm:block" />
          <span className="text-xs font-bold text-slate-900 uppercase tracking-wide">
            Work Risk Profile
          </span>
        </div>

        <button
          onClick={() => {
            refetchRisk();
            refetchSignals();
          }}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 text-xs font-medium text-slate-700 hover:text-slate-900 transition-colors shadow-xs self-start sm:self-auto cursor-pointer"
        >
          <RefreshCw size={12} />
          <span>Refresh Profile</span>
        </button>
      </div>

      {/* 1. Work Identity Header (WHAT IS THIS WORK?) */}
      <WorkIdentityHeader metadata={risk.metadata} />

      {/* 2. Priority Score & Key Ratios (HOW IMPORTANT IS IT? & WHAT SHOULD THE OFFICER DO?) */}
      <PriorityScoreCard risk={risk} />

      {/* 3. Record Coverage & Data Gap Advisory (HOW COMPLETE IS THE INFORMATION?) */}
      <CoverageWarningBanner coverageDetail={risk.data_coverage_detail} />

      {/* 4. Why This Work Was Prioritized (MAIN CONTENT SECTION) */}
      <WhyPrioritizedSection risk={risk} signalsData={signalsData} />

      {/* 5. Five Core Dimension Scores (Standardized 0–100 across 5 dimensions) */}
      <DimensionCardsGrid dimensions={risk.dimensions} />

      {/* 5B. Phase 2 Demonstration: Localized Administrative District Peer Benchmark */}
      <LocalizedPeerBenchmarkCard benchmark={risk.localized_benchmark} />

      {/* 5C. Signal Relationships (HOW DOES THE SYSTEM ARRIVE AT THIS ASSESSMENT?) */}
      <DependencyGraphVisualizer components={risk.dependency_graph_components} />

      {/* 6. Disaggregated Signals (Rule-based Findings, AI Observations, Documentation Gaps, Informational Notes) */}
      {signalsData && <CategorizedSignalsList signalsData={signalsData} />}

      {/* 7. Officer Verification & Review Panel (Future Read-Only Preview) */}
      <FutureOfficerReviewPanel />
    </div>
  );
};
