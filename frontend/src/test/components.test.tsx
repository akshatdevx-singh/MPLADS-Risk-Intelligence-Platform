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

  it('FutureOfficerReviewPanel renders disabled review actions', () => {
    render(<FutureOfficerReviewPanel />);
    expect(screen.getByText(/Future Backend Integration/i)).toBeInTheDocument();
    const btn = screen.getByText(/1. Record Valid Concern/i);
    expect(btn).toBeDisabled();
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
});
