import React, { useState, useEffect } from 'react';
import { Filter, X, Search, RotateCcw, Sparkles } from 'lucide-react';
import type { WorkFilterParams } from '../../api/types';

interface WorkFilterBarProps {
  filters: WorkFilterParams;
  onChange: (newFilters: WorkFilterParams) => void;
  onReset: () => void;
  totalResults: number;
}

export const WorkFilterBar: React.FC<WorkFilterBarProps> = ({
  filters,
  onChange,
  onReset,
  totalResults,
}) => {
  const [isExpanded, setIsExpanded] = useState(false);

  // Local state for debounced text inputs
  const [localSearch, setLocalSearch] = useState(filters.search || '');
  const [localState, setLocalState] = useState(filters.state || '');
  const [localConstituency, setLocalConstituency] = useState(filters.constituency || '');

  // Keep local inputs synchronized when external filters change (e.g. Reset or URL change)
  useEffect(() => {
    setLocalSearch(filters.search || '');
  }, [filters.search]);

  useEffect(() => {
    setLocalState(filters.state || '');
  }, [filters.state]);

  useEffect(() => {
    setLocalConstituency(filters.constituency || '');
  }, [filters.constituency]);

  const handleFieldChange = (key: keyof WorkFilterParams, value: any) => {
    onChange({
      ...filters,
      [key]: value === '' ? undefined : value,
      page: 1, // Reset to page 1 on filter change
    });
  };

  // Debounced update for search (300ms)
  useEffect(() => {
    const timer = setTimeout(() => {
      if (localSearch !== (filters.search || '')) {
        handleFieldChange('search', localSearch);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [localSearch]);

  // Debounced update for state (300ms)
  useEffect(() => {
    const timer = setTimeout(() => {
      if (localState !== (filters.state || '')) {
        handleFieldChange('state', localState);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [localState]);

  // Debounced update for constituency (300ms)
  useEffect(() => {
    const timer = setTimeout(() => {
      if (localConstituency !== (filters.constituency || '')) {
        handleFieldChange('constituency', localConstituency);
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [localConstituency]);

  const handleKeyDown = (key: keyof WorkFilterParams, value: string, e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleFieldChange(key, value);
    }
  };

  // Quick Preset Handlers
  const handlePresetSelect = (preset: string) => {
    const base: WorkFilterParams = {
      page: 1,
      page_size: filters.page_size || 20,
      sort_by: filters.sort_by || 'priority_desc',
      search: filters.search,
    };

    switch (preset) {
      case 'all':
        onChange(base);
        break;
      case 'ongoing':
        onChange({ ...base, source_completed: false });
        break;
      case 'serious':
        onChange({ ...base, priority_band: 'SERIOUS' });
        break;
      case 'high':
        onChange({ ...base, priority_band: 'HIGH' });
        break;
      case 'ml':
        onChange({ ...base, ml_observation_present: true });
        break;
      case 'single_record':
        onChange({ ...base, maximum_coverage: 20 });
        break;
      case 'multi_record':
        onChange({ ...base, minimum_coverage: 40 });
        break;
    }
  };

  const isPresetActive = (preset: string) => {
    switch (preset) {
      case 'all':
        return (
          !filters.priority_band &&
          filters.ml_observation_present === undefined &&
          filters.minimum_coverage === undefined &&
          filters.maximum_coverage === undefined &&
          filters.source_completed === undefined
        );
      case 'ongoing':
        return filters.source_completed === false;
      case 'serious':
        return filters.priority_band === 'SERIOUS';
      case 'high':
        return filters.priority_band === 'HIGH';
      case 'ml':
        return filters.ml_observation_present === true;
      case 'single_record':
        return filters.maximum_coverage === 20;
      case 'multi_record':
        return filters.minimum_coverage === 40;
      default:
        return false;
    }
  };

  const hasActiveFilters = Boolean(
    filters.priority_band ||
    filters.evidence_strength ||
    filters.ml_observation_present !== undefined ||
    filters.source_completed !== undefined ||
    filters.minimum_coverage !== undefined ||
    filters.maximum_coverage !== undefined ||
    filters.state ||
    filters.constituency ||
    filters.search ||
    (filters.sort_by && filters.sort_by !== 'priority_desc')
  );

  return (
    <div className="p-4 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-3">
      {/* Quick Filter Presets Row */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1 text-xs">
        <span className="text-[11px] font-semibold text-[#5F7183] mr-1 shrink-0">
          Quick Filters:
        </span>
        <button
          type="button"
          onClick={() => handlePresetSelect('all')}
          className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors cursor-pointer shrink-0 ${
            isPresetActive('all')
              ? 'bg-[#0B3D62] text-white border-[#0B3D62] shadow-xs'
              : 'bg-[#F4F7FA] text-[#17212B] border-[#D7E1EA] hover:bg-[#EAF4FB]'
          }`}
        >
          All Works
        </button>
        <button
          type="button"
          onClick={() => handlePresetSelect('ongoing')}
          className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors cursor-pointer shrink-0 ${
            isPresetActive('ongoing')
              ? 'bg-[#0B3D62] text-white border-[#0B3D62] font-semibold shadow-xs'
              : 'bg-[#F4F7FA] text-[#17212B] border-[#D7E1EA] hover:bg-[#EAF4FB]'
          }`}
        >
          Ongoing Works
        </button>
        <button
          type="button"
          onClick={() => handlePresetSelect('serious')}
          className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors cursor-pointer shrink-0 ${
            isPresetActive('serious')
              ? 'bg-[#FEF2F2] text-[#B91C1C] border-[#FCA5A5] font-semibold shadow-xs'
              : 'bg-[#F4F7FA] text-[#17212B] border-[#D7E1EA] hover:bg-[#FEF2F2] hover:text-[#B91C1C]'
          }`}
        >
          Serious Priority
        </button>
        <button
          type="button"
          onClick={() => handlePresetSelect('high')}
          className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors cursor-pointer shrink-0 ${
            isPresetActive('high')
              ? 'bg-[#FFF7ED] text-[#C2410C] border-[#FDBA74] font-semibold shadow-xs'
              : 'bg-[#F4F7FA] text-[#17212B] border-[#D7E1EA] hover:bg-[#FFF7ED] hover:text-[#C2410C]'
          }`}
        >
          High Priority
        </button>
        <button
          type="button"
          onClick={() => handlePresetSelect('ml')}
          className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors cursor-pointer shrink-0 ${
            isPresetActive('ml')
              ? 'bg-[#EAF4FB] text-[#0B3D62] border-[#93C5FD] font-semibold shadow-xs'
              : 'bg-[#F4F7FA] text-[#17212B] border-[#D7E1EA] hover:bg-[#EAF4FB]'
          }`}
        >
          <span className="flex items-center gap-1">
            <Sparkles size={12} className="text-[#1268A8]" />
            <span>With AI Observations</span>
          </span>
        </button>
        <button
          type="button"
          onClick={() => handlePresetSelect('single_record')}
          className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors cursor-pointer shrink-0 ${
            isPresetActive('single_record')
              ? 'bg-[#E2E8F0] text-[#0F172A] border-[#94A3B8] font-semibold shadow-xs'
              : 'bg-[#F4F7FA] text-[#17212B] border-[#D7E1EA] hover:bg-[#E2E8F0]'
          }`}
        >
          Single-Record Only (20%)
        </button>
        <button
          type="button"
          onClick={() => handlePresetSelect('multi_record')}
          className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors cursor-pointer shrink-0 ${
            isPresetActive('multi_record')
              ? 'bg-[#EAF4FB] text-[#0B3D62] border-[#93C5FD] font-semibold shadow-xs'
              : 'bg-[#F4F7FA] text-[#17212B] border-[#D7E1EA] hover:bg-[#EAF4FB]'
          }`}
        >
          Multi-Record Linked (≥40%)
        </button>
      </div>

      {/* Primary Search & Quick Filters */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3 pt-1">
        {/* Search Input (Debounced 300ms) */}
        <div className="relative flex-1">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            value={localSearch}
            onChange={(e) => setLocalSearch(e.target.value)}
            onKeyDown={(e) => handleKeyDown('search', localSearch, e)}
            placeholder="Search work ID, description, MP, constituency, or state..."
            className="w-full pl-9 pr-8 py-2 rounded-lg border border-slate-200 bg-slate-50 text-xs text-slate-900 placeholder-slate-400 focus:outline-hidden focus:border-sky-500 focus:bg-white transition-colors"
          />
          {localSearch && (
            <button
              onClick={() => {
                setLocalSearch('');
                handleFieldChange('search', undefined);
              }}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-700 cursor-pointer"
            >
              <X size={14} />
            </button>
          )}
        </div>

        {/* Priority & Sort Dropdowns */}
        <div className="flex items-center gap-2 flex-wrap">
          <select
            value={filters.priority_band || ''}
            onChange={(e) => handleFieldChange('priority_band', e.target.value)}
            className="px-3 py-2 rounded-lg border border-slate-200 bg-slate-50 text-xs text-slate-800 focus:outline-hidden focus:border-sky-500 focus:bg-white cursor-pointer"
            aria-label="Filter by priority band"
          >
            <option value="">All Priorities</option>
            <option value="SERIOUS">Serious Priority</option>
            <option value="HIGH">High Priority</option>
            <option value="MODERATE">Moderate Priority</option>
            <option value="LOW">Low Priority</option>
          </select>

          <select
            value={filters.sort_by || 'priority_desc'}
            onChange={(e) => handleFieldChange('sort_by', e.target.value)}
            className="px-3 py-2 rounded-lg border border-slate-200 bg-slate-50 text-xs text-slate-800 focus:outline-hidden focus:border-sky-500 focus:bg-white cursor-pointer"
            aria-label="Sort works by"
          >
            <option value="priority_desc">Priority: High to Low</option>
            <option value="priority_asc">Priority: Low to High</option>
            <option value="evidence_strength_desc">Evidence Strength</option>
            <option value="coverage_desc">Coverage: High to Low</option>
            <option value="coverage_asc">Coverage: Low to High</option>
            <option value="work_id_asc">Work ID: A to Z</option>
          </select>

          <button
            type="button"
            onClick={() => setIsExpanded((prev) => !prev)}
            className={`px-3 py-2 rounded-lg border text-xs flex items-center gap-1.5 transition-colors cursor-pointer ${
              isExpanded
                ? 'border-sky-300 bg-sky-50 text-sky-800 font-semibold shadow-xs'
                : 'border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100 hover:text-slate-900'
            }`}
          >
            <Filter size={13} />
            <span>More Filters</span>
          </button>

          {hasActiveFilters && (
            <button
              type="button"
              onClick={onReset}
              className="p-2 rounded-lg border border-slate-200 bg-slate-50 text-slate-500 hover:text-slate-800 hover:bg-slate-100 transition-colors cursor-pointer"
              title="Reset all filters"
            >
              <RotateCcw size={14} />
            </button>
          )}
        </div>
      </div>

      {/* Expanded Multi-Field Filters */}
      {isExpanded && (
        <div className="pt-3 border-t border-slate-100 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 bg-slate-50/50 p-3 rounded-lg border">
          {/* Evidence Strength */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-600 mb-1">
              Supporting Evidence
            </label>
            <select
              value={filters.evidence_strength || ''}
              onChange={(e) => handleFieldChange('evidence_strength', e.target.value)}
              className="w-full px-2.5 py-1.5 rounded border border-slate-200 bg-white text-xs text-slate-800 focus:outline-hidden focus:border-sky-500 cursor-pointer"
            >
              <option value="">All Evidence Levels</option>
              <option value="STRONG">Strong</option>
              <option value="MODERATE">Moderate</option>
              <option value="LIMITED">Limited</option>
              <option value="NONE">None</option>
            </select>
          </div>

          {/* ML Observation */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-600 mb-1">
              AI Observation
            </label>
            <select
              value={
                filters.ml_observation_present === undefined
                  ? ''
                  : String(filters.ml_observation_present)
              }
              onChange={(e) => {
                const val = e.target.value;
                handleFieldChange(
                  'ml_observation_present',
                  val === '' ? undefined : val === 'true'
                );
              }}
              className="w-full px-2.5 py-1.5 rounded border border-slate-200 bg-white text-xs text-slate-800 focus:outline-hidden focus:border-sky-500 cursor-pointer"
            >
              <option value="">All Works</option>
              <option value="true">With AI Observation</option>
              <option value="false">Without AI Observation</option>
            </select>
          </div>

          {/* Work Lifecycle Status */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-600 mb-1">
              Work Lifecycle
            </label>
            <select
              value={
                filters.source_completed === undefined
                  ? ''
                  : filters.source_completed === false
                  ? 'ongoing'
                  : 'completed'
              }
              onChange={(e) => {
                const val = e.target.value;
                handleFieldChange(
                  'source_completed',
                  val === '' ? undefined : val === 'completed'
                );
              }}
              className="w-full px-2.5 py-1.5 rounded border border-slate-200 bg-white text-xs text-slate-800 focus:outline-hidden focus:border-sky-500 cursor-pointer"
            >
              <option value="">All Lifecycles</option>
              <option value="ongoing">Ongoing Works Only (source_completed=false)</option>
              <option value="completed">Completed Works Only (source_completed=true)</option>
            </select>
          </div>

          {/* State Filter (Debounced 300ms) */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-600 mb-1">
              State (contains)
            </label>
            <input
              type="text"
              value={localState}
              onChange={(e) => setLocalState(e.target.value)}
              onKeyDown={(e) => handleKeyDown('state', localState, e)}
              placeholder="e.g. Gujarat, Delhi, Bihar..."
              className="w-full px-2.5 py-1.5 rounded border border-slate-200 bg-white text-xs text-slate-800 placeholder-slate-400 focus:outline-hidden focus:border-sky-500"
            />
          </div>

          {/* Constituency Filter (Debounced 300ms) */}
          <div>
            <label className="block text-[11px] font-semibold text-slate-600 mb-1">
              Constituency (contains)
            </label>
            <input
              type="text"
              value={localConstituency}
              onChange={(e) => setLocalConstituency(e.target.value)}
              onKeyDown={(e) => handleKeyDown('constituency', localConstituency, e)}
              placeholder="e.g. Vadodara, Varanasi..."
              className="w-full px-2.5 py-1.5 rounded border border-slate-200 bg-white text-xs text-slate-800 placeholder-slate-400 focus:outline-hidden focus:border-sky-500"
            />
          </div>
        </div>
      )}

      {/* Result Count Status Bar */}
      <div className="flex items-center justify-between text-xs text-slate-500 pt-1 font-mono">
        <span>
          Showing filtered results from 26,081 canonical works
        </span>
        <span className="font-semibold text-slate-700">{totalResults.toLocaleString()} records matched</span>
      </div>
    </div>
  );
};
