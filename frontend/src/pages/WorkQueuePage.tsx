import React, { useMemo } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useWorks } from '../api/queries';
import type { WorkFilterParams } from '../api/types';
import { WorkFilterBar } from '../components/works/WorkFilterBar';
import { WorkTable } from '../components/works/WorkTable';
import { WorkPagination } from '../components/works/WorkPagination';
import { LoadingState } from '../components/common/LoadingState';
import { ErrorState } from '../components/common/ErrorState';
import { EmptyState } from '../components/common/EmptyState';

export const WorkQueuePage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();

  // Parse filters from URL search parameters for linkability and bookmarking
  const filters: WorkFilterParams = useMemo(() => {
    return {
      page: Number(searchParams.get('page')) || 1,
      page_size: Number(searchParams.get('page_size')) || 20,
      priority_band: searchParams.get('priority_band') || undefined,
      evidence_strength: searchParams.get('evidence_strength') || undefined,
      recommended_action: searchParams.get('recommended_action') || undefined,
      state: searchParams.get('state') || undefined,
      constituency: searchParams.get('constituency') || undefined,
      mp_name: searchParams.get('mp_name') || undefined,
      work_status: searchParams.get('work_status') || undefined,
      work_category: searchParams.get('work_category') || undefined,
      ml_observation_present: searchParams.has('ml_observation_present')
        ? searchParams.get('ml_observation_present') === 'true'
        : undefined,
      source_completed: searchParams.has('source_completed')
        ? searchParams.get('source_completed') === 'true'
        : searchParams.get('ongoing') === 'true'
        ? false
        : undefined,
      minimum_coverage: searchParams.has('minimum_coverage')
        ? Number(searchParams.get('minimum_coverage'))
        : undefined,
      maximum_coverage: searchParams.has('maximum_coverage')
        ? Number(searchParams.get('maximum_coverage'))
        : undefined,
      search: searchParams.get('search') || undefined,
      sort_by: searchParams.get('sort_by') || 'priority_desc',
    };
  }, [searchParams]);

  const { data, isLoading, isError, error, refetch } = useWorks(filters);

  const updateFilters = (newFilters: WorkFilterParams) => {
    const params = new URLSearchParams();
    if (newFilters.page && newFilters.page > 1) params.set('page', String(newFilters.page));
    if (newFilters.page_size && newFilters.page_size !== 20) params.set('page_size', String(newFilters.page_size));
    if (newFilters.priority_band) params.set('priority_band', newFilters.priority_band);
    if (newFilters.evidence_strength) params.set('evidence_strength', newFilters.evidence_strength);
    if (newFilters.recommended_action) params.set('recommended_action', newFilters.recommended_action);
    if (newFilters.state) params.set('state', newFilters.state);
    if (newFilters.constituency) params.set('constituency', newFilters.constituency);
    if (newFilters.mp_name) params.set('mp_name', newFilters.mp_name);
    if (newFilters.work_status) params.set('work_status', newFilters.work_status);
    if (newFilters.work_category) params.set('work_category', newFilters.work_category);
    if (newFilters.source_completed !== undefined) {
      params.set('source_completed', String(newFilters.source_completed));
    }
    if (newFilters.ml_observation_present !== undefined) {
      params.set('ml_observation_present', String(newFilters.ml_observation_present));
    }
    if (newFilters.minimum_coverage !== undefined) {
      params.set('minimum_coverage', String(newFilters.minimum_coverage));
    }
    if (newFilters.maximum_coverage !== undefined) {
      params.set('maximum_coverage', String(newFilters.maximum_coverage));
    }
    if (newFilters.search) params.set('search', newFilters.search);
    if (newFilters.sort_by && newFilters.sort_by !== 'priority_desc') {
      params.set('sort_by', newFilters.sort_by);
    }
    setSearchParams(params);
  };

  const handleReset = () => {
    setSearchParams(new URLSearchParams());
  };

  return (
    <div className="space-y-4">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-1">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#17212B] font-sans">
            Work Queue
          </h1>
          <p className="text-sm text-[#5F7183] mt-0.5">
            Start with the works that need the most attention.
          </p>
        </div>
      </div>

      {/* Filter Toolbar */}
      <WorkFilterBar
        filters={filters}
        onChange={updateFilters}
        onReset={handleReset}
        totalResults={data?.total ?? 0}
      />

      {/* Active Ongoing Filter Callout */}
      {filters.source_completed === false && (
        <div className="flex items-center justify-between p-3 rounded-lg bg-[#EAF4FB] border border-[#BCE1F9] text-xs">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-[#1268A8] shrink-0" />
            <span className="font-semibold text-[#0B3D62]">
              Active Filter: Ongoing Works
            </span>
            <span className="text-[#5F7183] hidden sm:inline">
              — Displaying active in-progress works across Sanction, Vendor Identification, and Physical Inspection stages. Completed works excluded.
            </span>
          </div>
          <button
            type="button"
            onClick={() => updateFilters({ ...filters, source_completed: undefined, page: 1 })}
            className="text-[#1268A8] hover:text-[#0B3D62] font-semibold underline cursor-pointer shrink-0 ml-2"
          >
            Show all works
          </button>
        </div>
      )}

      {/* Main Table / State Container */}
      {isLoading ? (
        <LoadingState message="Fetching prioritized works from API..." />
      ) : isError ? (
        <ErrorState
          title="Failed to Load Work Queue"
          message={error instanceof Error ? error.message : 'Service error occurred.'}
          onRetry={() => refetch()}
        />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          title="No Matching Works Found"
          message="No canonical works matched the active search and filter criteria."
          actionLabel="Reset Filters"
          onAction={handleReset}
        />
      ) : (
        <div className="space-y-0">
          <WorkTable items={data.items} />
          <WorkPagination
            page={data.page}
            pageSize={data.page_size}
            total={data.total}
            totalPages={data.total_pages}
            onPageChange={(newPage) => updateFilters({ ...filters, page: newPage })}
            onPageSizeChange={(newSize) => updateFilters({ ...filters, page_size: newSize, page: 1 })}
          />
        </div>
      )}
    </div>
  );
};
