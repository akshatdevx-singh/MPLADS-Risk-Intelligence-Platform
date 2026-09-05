/**
 * TanStack Query hooks for the MPLADS Risk Intelligence Platform.
 * 
 * Provides automated caching, re-fetching control, and loading states.
 */

import { useQuery, keepPreviousData } from '@tanstack/react-query';
import {
  fetchHealth,
  fetchDashboardSummary,
  fetchWorks,
  fetchWorkRisk,
  fetchWorkSignals,
  searchWorks,
} from './client';
import type { WorkFilterParams } from './types';

export const queryKeys = {
  health: ['health'] as const,
  dashboardSummary: ['dashboard', 'summary'] as const,
  works: (params: WorkFilterParams) => ['works', params] as const,
  workRisk: (workId: string) => ['work', workId, 'risk'] as const,
  workSignals: (workId: string) => ['work', workId, 'signals'] as const,
  search: (query: string, limit?: number) => ['search', query, limit] as const,
};

export function useHealth() {
  return useQuery({
    queryKey: queryKeys.health,
    queryFn: fetchHealth,
    staleTime: 30_000,
    retry: 1,
  });
}

export function useDashboardSummary() {
  return useQuery({
    queryKey: queryKeys.dashboardSummary,
    queryFn: fetchDashboardSummary,
    staleTime: 300_000, // 5 minutes
    retry: 2,
  });
}

export function useWorks(params: WorkFilterParams) {
  return useQuery({
    queryKey: queryKeys.works(params),
    queryFn: () => fetchWorks(params),
    placeholderData: keepPreviousData,
    staleTime: 60_000,
  });
}

export function useWorkRisk(workId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.workRisk(workId || ''),
    queryFn: () => fetchWorkRisk(workId!),
    enabled: Boolean(workId),
    staleTime: 300_000,
  });
}

export function useWorkSignals(workId: string | undefined) {
  return useQuery({
    queryKey: queryKeys.workSignals(workId || ''),
    queryFn: () => fetchWorkSignals(workId!),
    enabled: Boolean(workId),
    staleTime: 300_000,
  });
}

export function useWorkSearch(query: string, limit = 8) {
  const trimmed = query.trim();
  return useQuery({
    queryKey: queryKeys.search(trimmed, limit),
    queryFn: () => searchWorks(trimmed, limit),
    enabled: trimmed.length >= 2,
    staleTime: 30_000,
  });
}
