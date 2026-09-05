import React from 'react';
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ExecutiveKPIs } from '../components/dashboard/ExecutiveKPIs';
import { PriorityDistributionChart } from '../components/dashboard/PriorityDistributionChart';
import { EvidenceAndCoverageBreakdown } from '../components/dashboard/EvidenceAndCoverageBreakdown';
import { DimensionStatisticsCards } from '../components/dashboard/DimensionStatisticsCards';
import { RecommendedActionsOverview } from '../components/dashboard/RecommendedActionsOverview';
import { WorkTable } from '../components/works/WorkTable';
import { PriorityScoreCard } from '../components/detail/PriorityScoreCard';
import { CoverageWarningBanner } from '../components/detail/CoverageWarningBanner';
import { DimensionCardsGrid } from '../components/detail/DimensionCardsGrid';
import { DependencyGraphVisualizer } from '../components/detail/DependencyGraphVisualizer';
import { CategorizedSignalsList } from '../components/detail/CategorizedSignalsList';

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>{children}</MemoryRouter>
    </QueryClientProvider>
  );
};

describe('Visual QA DOM Audit', () => {
  const summaryFixture: any = {
    pipeline_version: 'v1.0.0',
    methodology_reference: 'Stage 5A v1.2',
    total_canonical_works: 26081,
    unique_work_ids: 26081,
    priority_distribution: {},
    priority_bands: { LOW: 11914, MODERATE: 10401, HIGH: 3435, SERIOUS: 331 },
    priority_bands_pct: { LOW: 45.7, MODERATE: 39.9, HIGH: 13.2, SERIOUS: 1.3 },
    evidence_strength: { NONE: 143, LIMITED: 9749, MODERATE: 12277, STRONG: 3912 },
    evidence_strength_pct: { NONE: 0.5, LIMITED: 37.4, MODERATE: 47.1, STRONG: 15.0 },
    data_coverage: { '0-20%': 23901, '20-40%': 2149, '40-60%': 27, '60-80%': 1, '80-100%': 3 },
    data_coverage_pct: { '0-20%': 91.6, '20-40%': 8.2, '40-60%': 0.1, '60-80%': 0.0, '80-100%': 0.0 },
    recommended_actions: { 'Routine monitoring': 11914, 'Data completion + targeted verification': 10401 },
    recommended_actions_pct: { 'Routine monitoring': 45.7, 'Data completion + targeted verification': 39.9 },
    dimension_statistics: {
      Financial: { assessed_count: 22000, unassessed_count: 4081, mean: 45.2, median: 42.0, min: 0, max: 100 },
      Compliance: { assessed_count: 26081, unassessed_count: 0, mean: 32.1, median: 30.0, min: 0, max: 100 },
      Operational: { assessed_count: 21955, unassessed_count: 4126, mean: 28.4, median: 25.0, min: 0, max: 100 },
      Relationship: { assessed_count: 2182, unassessed_count: 23899, mean: 12.5, median: 10.0, min: 0, max: 100 },
      Evidence: { assessed_count: 31, unassessed_count: 26050, mean: 15.0, median: 12.0, min: 0, max: 100 },
    },
    ml_observation_present_count: 2647,
  };

  it('verifies Dashboard Executive KPIs render authoritative numbers', () => {
    render(<ExecutiveKPIs summary={summaryFixture} />);
    expect(screen.getByText('26,081')).toBeInTheDocument();
    expect(screen.getByText('3,766')).toBeInTheDocument(); // 331 + 3,435
    expect(screen.getByText('2,647')).toBeInTheDocument();
  });

  it('verifies Priority Distribution Chart renders all 4 priority bands with counts', () => {
    const Wrapper = createWrapper();
    render(<PriorityDistributionChart summary={summaryFixture} />, { wrapper: Wrapper });
    expect(screen.getByText('331')).toBeInTheDocument();
    expect(screen.getByText('3,435')).toBeInTheDocument();
    expect(screen.getByText('10,401')).toBeInTheDocument();
    expect(screen.getByText('11,914')).toBeInTheDocument();
  });

  it('verifies Work Detail for WS/MP18058/2025-2026/161044 renders 79.0 and SERIOUS with neutral coverage warning', () => {
    const riskFixture: any = {
      work_id: 'WS/MP18058/2025-2026/161044',
      overall_priority: 79.0,
      priority_band: 'SERIOUS',
      evidence_strength: 'STRONG',
      data_coverage_pct: 20.0,
      recommended_action: 'Data completion + targeted verification',
      dimensions: {
        Financial: { dimension_name: 'Financial', weight: 25.0, available: true, score: 99.0, assessable_families: [], contributing_families: ['FINANCIAL_BENCHMARK', 'ML_ANOMALY'] },
        Compliance: { dimension_name: 'Compliance', weight: 20.0, available: true, score: 70.0, assessable_families: [], contributing_families: ['TIMELINE_COMPLIANCE'] },
        Operational: { dimension_name: 'Operational', weight: 20.0, available: true, score: 63.0, assessable_families: [], contributing_families: ['ACTIVITY_STALL'] },
        Relationship: { dimension_name: 'Relationship', weight: 15.0, available: false, score: null, assessable_families: [], contributing_families: [] },
        Evidence: { dimension_name: 'Evidence', weight: 20.0, available: false, score: null, assessable_families: [], contributing_families: [] },
      },
      data_coverage_detail: {
        sanction_data_available: true,
        expenditure_data_available: false,
        completion_data_available: false,
        vendor_data_available: false,
        evidence_data_available: false,
        data_coverage_percentage: 20.0,
      },
      active_substantive_families: ['TIMELINE_COMPLIANCE', 'FINANCIAL_BENCHMARK', 'ACTIVITY_STALL', 'ML_ANOMALY'],
      effective_independent_count: 3.0,
      total_signal_count: 4,
      ml_observation_present: true,
      dependency_graph_components: [
        {
          component_id: 1,
          anchor_family: 'FINANCIAL_BENCHMARK',
          anchor_score: 72.0,
          member_families: ['TIMELINE_COMPLIANCE', 'ML_ANOMALY', 'FINANCIAL_BENCHMARK'],
          multipliers: { TIMELINE_COMPLIANCE: 0.5, ML_ANOMALY: 0.5, FINANCIAL_BENCHMARK: 1.0 },
        },
        {
          component_id: 2,
          anchor_family: 'ACTIVITY_STALL',
          anchor_score: 63.0,
          member_families: ['ACTIVITY_STALL'],
          multipliers: { ACTIVITY_STALL: 1.0 },
        },
      ],
      contributing_families: {},
      top_signals_summary: [],
    };

    render(<PriorityScoreCard risk={riskFixture} />);
    expect(screen.getByText('79.0')).toBeInTheDocument();
    expect(screen.getByText('SERIOUS PRIORITY')).toBeInTheDocument();
    expect(screen.getByText('STRONG')).toBeInTheDocument();
    expect(screen.getByText('3.0')).toBeInTheDocument(); // Effective Indep. Count

    render(<CoverageWarningBanner coverageDetail={riskFixture.data_coverage_detail} />);
    expect(screen.getByText(/Record Coverage & Data Availability: 20%/i)).toBeInTheDocument();
    expect(screen.getByText(/Incomplete data does NOT mean low risk/i)).toBeInTheDocument();

    render(<DimensionCardsGrid dimensions={riskFixture.dimensions} />);
    expect(screen.getByText('99.0')).toBeInTheDocument();
    expect(screen.getByText('70.0')).toBeInTheDocument();
    expect(screen.getByText('63.0')).toBeInTheDocument();
    const notAssessed = screen.getAllByText('Not Assessed');
    expect(notAssessed.length).toBe(2);

    render(<DependencyGraphVisualizer components={riskFixture.dependency_graph_components} />);
    expect(screen.getByText('Component #1')).toBeInTheDocument();
    expect(screen.getAllByText('ANCHOR').length).toBe(2);
    expect(screen.getAllByText('1.00×').length).toBe(2);
    expect(screen.getAllByText('CORROBORATING').length).toBe(2);
    expect(screen.getAllByText('0.50×').length).toBe(2);
  });
});
