import React from 'react';
import { useDashboardSummary } from '../api/queries';
import { DashboardHero } from '../components/dashboard/DashboardHero';
import { ExecutiveKPIs } from '../components/dashboard/ExecutiveKPIs';
import { OngoingWorksCard } from '../components/dashboard/OngoingWorksCard';
import { PriorityDistributionChart } from '../components/dashboard/PriorityDistributionChart';
import { TopPriorityQueuePreview } from '../components/dashboard/TopPriorityQueuePreview';
import { WhatWeCheck } from '../components/dashboard/WhatWeCheck';
import { SimpleExampleSection } from '../components/dashboard/SimpleExampleSection';
import { HumanVerificationSection } from '../components/dashboard/HumanVerificationSection';
import { HowItWorksSection } from '../components/dashboard/HowItWorksSection';
import { RecordCoverageSection } from '../components/dashboard/RecordCoverageSection';
import { LoadingState } from '../components/common/LoadingState';
import { ErrorState } from '../components/common/ErrorState';

export const DashboardPage: React.FC = () => {
  const { data: summary, isLoading, isError, error, refetch } = useDashboardSummary();

  if (isLoading) {
    return <LoadingState message="Loading risk intelligence dashboard summary..." />;
  }

  if (isError || !summary) {
    return (
      <ErrorState
        title="Dashboard Summary Unavailable"
        message={error instanceof Error ? error.message : 'Failed to load executive summary.'}
        onRetry={() => refetch()}
      />
    );
  }

  return (
    <div className="space-y-8 pb-10">
      {/* 1. First Viewport: Hero with Parliament Imagery & Core Positioning */}
      <DashboardHero />

      {/* 2. Executive Numbers: Large Typography (32–42px) & Short Labels */}
      <ExecutiveKPIs summary={summary} />

      {/* 2b. Ongoing Works Action Callout: Direct Entry Point to Ongoing Early Warning Queue */}
      <OngoingWorksCard />

      {/* 3. Priority Overview: Single Clean Horizontal Bar & Compact Labels */}
      <PriorityDistributionChart summary={summary} />

      {/* 4. Top Priority Works: Live Triage Queue Preview */}
      <TopPriorityQueuePreview />

      {/* 5. What We Check: 5 Dimensions & Approved Weights */}
      <div id="about-scheme">
        <WhatWeCheck />
      </div>

      {/* 6. Real-Life Example: MPLADS Work Site & DETECT -> EXPLAIN -> VERIFY Flow */}
      <SimpleExampleSection />

      {/* 7. Human Verification: Field Officers & Human-in-the-Loop Principles */}
      <HumanVerificationSection />

      {/* 8. How It Works: 5-Step Transparent Analytical Pipeline */}
      <HowItWorksSection />

      {/* 9. Record Coverage: Data Availability Distribution & Data Gap Notice */}
      <RecordCoverageSection summary={summary} />
    </div>
  );
};

