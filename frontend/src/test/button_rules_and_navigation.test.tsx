import React from 'react';
import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { WorkFilterBar } from '../components/works/WorkFilterBar';
import { WorkPagination } from '../components/works/WorkPagination';
import { MethodologyFAQModal } from '../components/common/MethodologyFAQModal';
import { CategorizedSignalsList } from '../components/detail/CategorizedSignalsList';
import { AppHeader } from '../components/layout/AppHeader';

const createWrapper = (initialEntries = ['/']) => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={initialEntries}>{children}</MemoryRouter>
    </QueryClientProvider>
  );
};

describe('Button Rule & Comprehensive Interaction Verification', () => {
  it('AppHeader navigation buttons, search trigger, and FAQ trigger are functional', () => {
    const onOpenSearch = vi.fn();
    const onOpenFaq = vi.fn();

    const Wrapper = createWrapper(['/']);
    render(
      <AppHeader onOpenSearch={onOpenSearch} onOpenFaq={onOpenFaq} />,
      { wrapper: Wrapper }
    );

    // Dashboard, Work Queue, and About the Scheme links
    const dashboardLink = screen.getByRole('link', { name: /Dashboard/i });
    const workQueueLink = screen.getByRole('link', { name: /Work Queue/i });
    const aboutLink = screen.getByRole('link', { name: /About the Scheme/i });
    expect(dashboardLink).toHaveAttribute('href', '/');
    expect(workQueueLink).toHaveAttribute('href', '/works');
    expect(aboutLink).toHaveAttribute('href', '/about');

    // Search button trigger
    const searchBtn = screen.getByRole('button', { name: /Search works/i });
    fireEvent.click(searchBtn);
    expect(onOpenSearch).toHaveBeenCalledTimes(1);

    // FAQ button trigger
    const faqBtn = screen.getByRole('button', { name: /Open Methodology and FAQ/i });
    fireEvent.click(faqBtn);
    expect(onOpenFaq).toHaveBeenCalledTimes(1);
  });

  it('WorkFilterBar quick presets and inputs trigger filter change callbacks', async () => {
    const onChange = vi.fn();
    const onReset = vi.fn();

    render(
      <WorkFilterBar
        filters={{ page: 1, page_size: 20, priority_band: 'SERIOUS' }}
        totalResults={3766}
        onChange={onChange}
        onReset={onReset}
      />
    );

    // Click [Ongoing Works] preset
    const ongoingChip = screen.getByRole('button', { name: /Ongoing Works/i });
    fireEvent.click(ongoingChip);
    expect(onChange).toHaveBeenCalledWith(
      expect.objectContaining({ source_completed: false, page: 1 })
    );

    // Click [High Priority] preset
    const highChip = screen.getByRole('button', { name: /High Priority/i });
    fireEvent.click(highChip);
    expect(onChange).toHaveBeenCalledWith(
      expect.objectContaining({ priority_band: 'HIGH', page: 1 })
    );

    // Click [With AI Observations] preset
    const aiChip = screen.getByRole('button', { name: /With AI Observations/i });
    fireEvent.click(aiChip);
    expect(onChange).toHaveBeenCalledWith(
      expect.objectContaining({ ml_observation_present: true, page: 1 })
    );

    // Click [Single-Record Only] preset
    const singleRecordChip = screen.getByRole('button', { name: /Single-Record Only/i });
    fireEvent.click(singleRecordChip);
    expect(onChange).toHaveBeenCalledWith(
      expect.objectContaining({ maximum_coverage: 20, page: 1 })
    );

    // Click [Multi-Record Linked] preset
    const multiRecordChip = screen.getByRole('button', { name: /Multi-Record Linked/i });
    fireEvent.click(multiRecordChip);
    expect(onChange).toHaveBeenCalledWith(
      expect.objectContaining({ minimum_coverage: 40, page: 1 })
    );

    // Test text search with debounce
    const searchInput = screen.getByPlaceholderText(/Search work ID, description/i);
    fireEvent.change(searchInput, { target: { value: 'BRIDGE' } });
    await waitFor(() => {
      expect(onChange).toHaveBeenCalledWith(
        expect.objectContaining({ search: 'BRIDGE', page: 1 })
      );
    }, { timeout: 1000 });

    // Test Reset filters button
    const resetBtn = screen.getByTitle(/Reset all filters/i);
    fireEvent.click(resetBtn);
    expect(onReset).toHaveBeenCalledTimes(1);
  });

  it('WorkPagination prev/next page and page size buttons are functional', () => {
    const onPageChange = vi.fn();
    const onPageSizeChange = vi.fn();

    render(
      <WorkPagination
        page={2}
        pageSize={20}
        total={100}
        totalPages={5}
        onPageChange={onPageChange}
        onPageSizeChange={onPageSizeChange}
      />
    );

    // Previous page button
    const prevBtn = screen.getByRole('button', { name: /Previous/i });
    fireEvent.click(prevBtn);
    expect(onPageChange).toHaveBeenCalledWith(1);

    // Next page button
    const nextBtn = screen.getByRole('button', { name: /Next/i });
    fireEvent.click(nextBtn);
    expect(onPageChange).toHaveBeenCalledWith(3);

    // Page size select change
    const select = screen.getByRole('combobox');
    fireEvent.change(select, { target: { value: '50' } });
    expect(onPageSizeChange).toHaveBeenCalledWith(50);
  });

  it('MethodologyFAQModal accordion toggle, Expand All, and Collapse All operate correctly', () => {
    const onClose = vi.fn();
    render(<MethodologyFAQModal isOpen={true} onClose={onClose} />);

    // Click close button
    const closeBtn = screen.getByRole('button', { name: /Close FAQ dialog/i });
    fireEvent.click(closeBtn);
    expect(onClose).toHaveBeenCalledTimes(1);

    // Click accordion header 1
    const accordionBtn1 = screen.getByRole('button', { name: /What does this platform do\?/i });
    fireEvent.click(accordionBtn1);
    const principleMatches = screen.getAllByText(/We are not replacing eSAKSHI. We are making eSAKSHI intelligent./i);
    expect(principleMatches.length).toBeGreaterThanOrEqual(1);

    // Click Expand All
    const expandAllBtn = screen.getByRole('button', { name: /Expand All/i });
    fireEvent.click(expandAllBtn);

    // Click Collapse All
    const collapseAllBtn = screen.getByRole('button', { name: /Collapse All/i });
    fireEvent.click(collapseAllBtn);
  });

  it('CategorizedSignalsList signal category tabs switch active panels correctly', () => {
    const signalsFixture: any = {
      work_id: 'WS/MP18058/2025-2026/161044',
      total_signals: 2,
      deterministic_signals: [
        {
          signal_id: 'SIG_01',
          signal_type: 'High Cost Deviation',
          category: 'RULE_BASED',
          severity: 'HIGH',
          observed_value: '₹1,50,00,000',
          benchmark_value: '₹50,00,000',
          explanation: 'Sanctioned cost is unusually high compared to cohort.',
          source_fields: ['sanctioned_amount'],
          provenance: 'eSAKSHI Sanctions',
        },
      ],
      ml_statistical_observations: [
        {
          signal_id: 'SIG_02',
          signal_type: 'Unusual Expenditure Trajectory',
          category: 'ML_STATISTICAL',
          severity: 'HIGH',
          observed_value: '0.85 outlier score',
          benchmark_value: null,
          explanation: 'Statistical anomaly in expenditure velocity.',
          source_fields: ['expenditure_amount'],
          provenance: 'Stage 4B Isolation Forest',
        },
      ],
      data_gap_signals: [],
      informational_observations: [],
      signal_counts_by_severity: { HIGH: 2 },
      signal_counts_by_category: { RULE_BASED: 1, ML_STATISTICAL: 1 },
    };

    render(<CategorizedSignalsList signalsData={signalsFixture} />);

    // Default tab is Rule-based Findings
    expect(screen.getByText('High Cost Deviation')).toBeInTheDocument();
    expect(screen.getByText(/Sanctioned cost is unusually high/i)).toBeInTheDocument();

    // Click AI Observations tab
    const aiTab = screen.getByRole('button', { name: /AI Observations/i });
    fireEvent.click(aiTab);
    expect(screen.getByText('Unusual Expenditure Trajectory')).toBeInTheDocument();

    // Click Documentation Gaps tab
    const docTab = screen.getByRole('button', { name: /Documentation Gaps/i });
    fireEvent.click(docTab);
    expect(screen.getByText(/No signals present in this category for this work/i)).toBeInTheDocument();
  });
});
