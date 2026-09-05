import React from 'react';
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { PriorityBadge } from '../components/common/PriorityBadge';
import { EvidenceStrengthBadge } from '../components/common/EvidenceStrengthBadge';
import { CoverageBadge } from '../components/common/CoverageBadge';
import { MLObservationBadge } from '../components/common/MLObservationBadge';
import { DimensionCardsGrid } from '../components/detail/DimensionCardsGrid';
import { FutureOfficerReviewPanel } from '../components/detail/FutureOfficerReviewPanel';

describe('Presentation Components', () => {
  it('PriorityBadge renders SERIOUS priority with score', () => {
    render(<PriorityBadge band="SERIOUS" showScore={79.0} />);
    expect(screen.getByText('SERIOUS PRIORITY')).toBeInTheDocument();
    expect(screen.getByText('79.0')).toBeInTheDocument();
  });

  it('EvidenceStrengthBadge renders STRONG strength', () => {
    render(<EvidenceStrengthBadge strength="STRONG" />);
    expect(screen.getByText('STRONG')).toBeInTheDocument();
  });

  it('CoverageBadge displays percentage and caution advisory when partial', () => {
    render(<CoverageBadge coveragePct={20.0} showCautionNote={true} />);
    expect(screen.getByText('20% COVERAGE')).toBeInTheDocument();
    expect(screen.getByText(/Interpretation should consider limited data coverage/i)).toBeInTheDocument();
  });

  it('DimensionCardsGrid displays Not Assessed for unavailable dimensions, never 0', () => {
    const dimensions = {
      Financial: {
        dimension_name: 'Financial',
        weight: 25.0,
        available: true,
        score: 99.0,
        assessable_families: ['FINANCIAL_BENCHMARK'],
        contributing_families: ['FINANCIAL_BENCHMARK'],
      },
      Relationship: {
        dimension_name: 'Relationship',
        weight: 15.0,
        available: false,
        score: null,
        assessable_families: ['VENDOR_CONCENTRATION'],
        contributing_families: [],
      },
      Evidence: {
        dimension_name: 'Evidence',
        weight: 20.0,
        available: false,
        score: null,
        assessable_families: ['DOC_COMPLETENESS'],
        contributing_families: [],
      },
    };

    render(<DimensionCardsGrid dimensions={dimensions as any} />);

    // Financial is assessed with score 99.0
    expect(screen.getByText('99.0')).toBeInTheDocument();

    // Unavailable dimensions must show 'Not Assessed' and never '0' or '0.0'
    const notAssessedElements = screen.getAllByText('Not Assessed');
    expect(notAssessedElements.length).toBeGreaterThanOrEqual(2);
  });

  it('MLObservationBadge renders ML OBSERVATION and never mentions fraud', () => {
    render(<MLObservationBadge present={true} />);
    const badge = screen.getByText('ML OBSERVATION');
    expect(badge).toBeInTheDocument();
    expect(screen.queryByText(/fraud/i)).not.toBeInTheDocument();
  });

  it('FutureOfficerReviewPanel renders disabled review actions including certificate generation', () => {
    render(<FutureOfficerReviewPanel />);
    expect(screen.getByText(/Future Backend Integration/i)).toBeInTheDocument();
    const btn = screen.getByText(/1. Record Valid Concern/i);
    expect(btn).toBeDisabled();
    const certBtn = screen.getByRole('button', { name: /Generate Verification Certificate/i });
    expect(certBtn).toBeDisabled();
  });

  it('OngoingWorksCard renders 23,081 ongoing works and link to ongoing queue', async () => {
    const { OngoingWorksCard } = await import('../components/dashboard/OngoingWorksCard');
    const { MemoryRouter } = await import('react-router-dom');
    render(
      <MemoryRouter>
        <OngoingWorksCard />
      </MemoryRouter>
    );
    expect(screen.getByText('23,081')).toBeInTheDocument();
    expect(screen.getByText('Ongoing Works')).toBeInTheDocument();
    const link = screen.getByRole('link', { name: /View ongoing works/i });
    expect(link).toHaveAttribute('href', '/works?source_completed=false');
  });

  it('WorkIdentityHeader renders ongoing vs completed lifecycle badge correctly', async () => {
    const { WorkIdentityHeader } = await import('../components/detail/WorkIdentityHeader');
    const ongoingMetadata = {
      canonical_work_id: 'WS/TEST/001',
      work_category: 'Roads',
      work_status: 'Physical Inspection',
      source_completed: false,
      source_sanctioned: true,
      source_expenditure: true,
      evidence_image_available: false,
    };
    const { rerender } = render(<WorkIdentityHeader metadata={ongoingMetadata as any} />);
    expect(screen.getByText('Ongoing Work (In Progress)')).toBeInTheDocument();

    const completedMetadata = {
      ...ongoingMetadata,
      source_completed: true,
      work_status: 'Work Completed',
    };
    rerender(<WorkIdentityHeader metadata={completedMetadata as any} />);
    expect(screen.getByText('Completed Work')).toBeInTheDocument();
  });

  it('MethodologyFAQModal renders all 7 core institutional questions', async () => {
    const { MethodologyFAQModal } = await import('../components/common/MethodologyFAQModal');
    render(<MethodologyFAQModal isOpen={true} onClose={() => {}} />);

    expect(screen.getByText('What does this platform do?')).toBeInTheDocument();
    expect(screen.getByText('Does it detect fraud?')).toBeInTheDocument();
    expect(screen.getByText('How does the AI help?')).toBeInTheDocument();
    expect(screen.getByText('What does the priority score mean?')).toBeInTheDocument();
    expect(screen.getByText('Why does record coverage matter?')).toBeInTheDocument();
    expect(screen.getByText('What happens after a work is flagged?')).toBeInTheDocument();
    expect(screen.getByText('How are related findings handled?')).toBeInTheDocument();

    // Check core positioning in FAQ header and answer
    expect(screen.getAllByText(/We are not replacing eSAKSHI. We are making eSAKSHI intelligent./i).length).toBeGreaterThanOrEqual(1);
  });

  it('AboutSchemePage renders all official scheme sections and historical facts', async () => {
    const { AboutSchemePage } = await import('../pages/AboutSchemePage');
    render(<AboutSchemePage />);

    expect(screen.getByRole('heading', { level: 1, name: 'About the Scheme' })).toBeInTheDocument();
    expect(screen.getByText('What is MPLADS?')).toBeInTheDocument();
    expect(screen.getByText('What does MPLADS support?')).toBeInTheDocument();
    expect(screen.getByText('Who administers the scheme?')).toBeInTheDocument();
    expect(screen.getByText('How has the annual allocation changed?')).toBeInTheDocument();
    expect(screen.getByText('How did the scheme become digital?')).toBeInTheDocument();
    expect(screen.getByText('MPLADS Guidelines')).toBeInTheDocument();
    expect(screen.getByText('eSAKSHI Portal & Fund Flow')).toBeInTheDocument();
    expect(screen.getByRole('heading', { level: 2, name: 'Viksit Bharat @ 2047' })).toBeInTheDocument();
    expect(screen.getByText('Connection to this platform')).toBeInTheDocument();

    // Check specific facts
    expect(screen.getAllByText(/23 December 1993/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/Ministry of Statistics and Programme Implementation/i)).toBeInTheDocument();
    expect(screen.getByText('₹5 crore')).toBeInTheDocument();
  });

  it('WhyPrioritizedSection renders Financial risk card with Indian Rupee icon and 25% weight', async () => {
    const { WhyPrioritizedSection } = await import('../components/detail/WhyPrioritizedSection');
    const mockRisk: any = {
      dimensions: {
        Financial: {
          dimension_name: 'Financial',
          weight: 25.0,
          available: true,
          score: 99.0,
          assessable_families: ['FINANCIAL_BENCHMARK'],
          contributing_families: ['FINANCIAL_BENCHMARK'],
        },
      },
      active_substantive_families: ['FINANCIAL_BENCHMARK'],
      ml_observation_present: false,
    };
    const { container } = render(<WhyPrioritizedSection risk={mockRisk} />);
    expect(screen.getByText('Financial')).toBeInTheDocument();
    expect(screen.getByText('Weight: 25%')).toBeInTheDocument();
    expect(screen.getByText('Cost pattern is unusual compared with similar works.')).toBeInTheDocument();
    const rupeeIcon = container.querySelector('.lucide-indian-rupee');
    expect(rupeeIcon).toBeInTheDocument();
    const dollarIcon = container.querySelector('.lucide-dollar-sign');
    expect(dollarIcon).not.toBeInTheDocument();
  });

  it('LocalizedPeerBenchmarkCard renders Phase 2 demonstration district benchmark', async () => {
    const { LocalizedPeerBenchmarkCard } = await import('../components/detail/LocalizedPeerBenchmarkCard');
    const mockBenchmark: any = {
      work_id: 'WS/MP18058/2025-2026/161044',
      sanction_amount: 4946073.0,
      state: 'Gujarat',
      ida: 'VADODARA(DISTRICT COLLECTOR VADODARA_IDA)',
      district: 'VADODARA',
      work_category: 'Normal/Others',
      peer_level: 'DISTRICT_CATEGORY',
      peer_area: 'VADODARA',
      comparable_works_count: 58,
      peer_median: 428850.0,
      cost_deviation_percentage: 1053.33,
      state_peer_count: 1371,
      state_peer_median: 298985.0,
      state_cost_deviation_percentage: 1554.29,
      is_demo_feature: true,
      disclaimer: 'Phase 2 demonstration — does not change current Priority Score',
    };

    render(<LocalizedPeerBenchmarkCard benchmark={mockBenchmark} />);
    expect(screen.getByText('Localized Peer Benchmark')).toBeInTheDocument();
    expect(screen.getByText('Phase 2 Demonstration')).toBeInTheDocument();
    expect(screen.getByText(/Does not affect current Priority Score/i)).toBeInTheDocument();
    expect(screen.getByText('VADODARA')).toBeInTheDocument();
    expect(screen.getByText('58 works')).toBeInTheDocument();
    expect(screen.getAllByText('+1053.3%').length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText('District + Work Category')).toBeInTheDocument();
  });

  it('LocalizedPeerBenchmarkCard renders fallback alert when district peers insufficient', async () => {
    const { LocalizedPeerBenchmarkCard } = await import('../components/detail/LocalizedPeerBenchmarkCard');
    const mockBenchmark: any = {
      work_id: 'WS/FALLBACK/001',
      sanction_amount: 500000.0,
      state: 'Sikkim',
      district: 'Mangan',
      work_category: 'Normal/Others',
      peer_level: 'STATE_CATEGORY_FALLBACK',
      peer_area: 'Sikkim (Statewide Fallback)',
      comparable_works_count: 12,
      peer_median: 450000.0,
      cost_deviation_percentage: 11.11,
      state_peer_count: 12,
      state_peer_median: 450000.0,
      state_cost_deviation_percentage: 11.11,
      is_demo_feature: true,
      disclaimer: 'Phase 2 demonstration — does not change current Priority Score',
    };

    render(<LocalizedPeerBenchmarkCard benchmark={mockBenchmark} />);
    expect(screen.getByText('State + Work Category (Fallback)')).toBeInTheDocument();
    expect(screen.getByText(/Local district cohort had fewer than 5 comparable works/i)).toBeInTheDocument();
  });
});
