/**
 * Centralized API Client for MPLADS Risk Intelligence & Early Warning Platform.
 * 
 * All network communication goes through this client.
 * Base URL is configurable via VITE_API_BASE_URL environment variable.
 * No internal file paths or raw exceptions are leaked in user-facing error messages.
 */

import type {
  HealthResponse,
  DashboardSummaryResponse,
  WorkListResponse,
  WorkRiskResponse,
  CategorizedSignalsResponse,
  SearchResponse,
  WorkFilterParams,
  ApiError,
} from './types';

// Default to backend server port 8000 in development, or relative in production
export const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'
).replace(/\/+$/, '');

export class RiskApiClientError extends Error {
  status: number;
  errorDetail: string;

  constructor(status: number, message: string, detail: string) {
    super(message);
    this.name = 'RiskApiClientError';
    this.status = status;
    this.errorDetail = detail;
  }
}

/**
 * Sanitizes backend error messages to prevent internal filesystem path leakage.
 */
function sanitizeErrorMessage(status: number, rawDetail?: string): string {
  if (status === 503) {
    return 'Risk intelligence service is temporarily unavailable. Required data artifacts may be initializing.';
  }
  if (status === 404) {
    return 'The requested record was not found in the authorized dataset.';
  }
  if (status >= 500) {
    return 'An internal processing error occurred in the risk intelligence service.';
  }
  if (rawDetail) {
    // Strip any path-like patterns if accidentally present
    const cleaned = rawDetail.replace(/([a-zA-Z]:)?[\\/][\w./\\-]+/g, '[system resource]');
    return cleaned;
  }
  return `Service responded with status ${status}`;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE_URL}${path}`;

  try {
    const response = await fetch(url, {
      headers: {
        Accept: 'application/json',
        'Content-Type': 'application/json',
      },
      ...options,
    });

    if (!response.ok) {
      let rawDetail = '';
      try {
        const errorBody: ApiError = await response.json();
        rawDetail = errorBody.detail || errorBody.error || '';
      } catch {
        rawDetail = response.statusText;
      }

      const safeMessage = sanitizeErrorMessage(response.status, rawDetail);
      throw new RiskApiClientError(response.status, safeMessage, rawDetail);
    }

    return (await response.json()) as T;
  } catch (err: unknown) {
    if (err instanceof RiskApiClientError) {
      throw err;
    }
    // Network or connection failure
    throw new RiskApiClientError(
      0,
      'Unable to reach Risk Intelligence API service. Please verify that the backend service is operational.',
      err instanceof Error ? err.message : 'Network error'
    );
  }
}

// ==============================================================================
// API FUNCTIONS
// ==============================================================================

/**
 * Health check and artifact availability.
 */
export async function fetchHealth(): Promise<HealthResponse> {
  return request<HealthResponse>('/api/health');
}

/**
 * Aggregate executive summary for the dashboard.
 */
export async function fetchDashboardSummary(): Promise<DashboardSummaryResponse> {
  return request<DashboardSummaryResponse>('/api/dashboard/summary');
}

/**
 * Paginated and filtered canonical works listing.
 */
export async function fetchWorks(params: WorkFilterParams = {}): Promise<WorkListResponse> {
  const searchParams = new URLSearchParams();

  if (params.page !== undefined) searchParams.set('page', String(params.page));
  if (params.page_size !== undefined) searchParams.set('page_size', String(params.page_size));
  if (params.priority_band) searchParams.set('priority_band', params.priority_band);
  if (params.evidence_strength) searchParams.set('evidence_strength', params.evidence_strength);
  if (params.recommended_action) searchParams.set('recommended_action', params.recommended_action);
  if (params.minimum_priority !== undefined) searchParams.set('minimum_priority', String(params.minimum_priority));
  if (params.maximum_priority !== undefined) searchParams.set('maximum_priority', String(params.maximum_priority));
  if (params.state) searchParams.set('state', params.state);
  if (params.constituency) searchParams.set('constituency', params.constituency);
  if (params.mp_name) searchParams.set('mp_name', params.mp_name);
  if (params.work_status) searchParams.set('work_status', params.work_status);
  if (params.work_category) searchParams.set('work_category', params.work_category);
  if (params.source_sanctioned !== undefined) searchParams.set('source_sanctioned', String(params.source_sanctioned));
  if (params.source_expenditure !== undefined) searchParams.set('source_expenditure', String(params.source_expenditure));
  if (params.source_completed !== undefined) searchParams.set('source_completed', String(params.source_completed));
  if (params.ml_observation_present !== undefined) searchParams.set('ml_observation_present', String(params.ml_observation_present));
  if (params.minimum_coverage !== undefined) searchParams.set('minimum_coverage', String(params.minimum_coverage));
  if (params.maximum_coverage !== undefined) searchParams.set('maximum_coverage', String(params.maximum_coverage));
  if (params.search) searchParams.set('search', params.search);
  if (params.sort_by) searchParams.set('sort_by', params.sort_by);

  const queryString = searchParams.toString();
  return request<WorkListResponse>(`/api/works${queryString ? `?${queryString}` : ''}`);
}

/**
 * Complete Stage 5B work risk profile and explanation.
 */
export async function fetchWorkRisk(workId: string): Promise<WorkRiskResponse> {
  const encodedId = encodeURIComponent(workId);
  return request<WorkRiskResponse>(`/api/works/${encodedId}/risk`);
}

/**
 * Disaggregated deterministic monitoring and ML statistical observation signals.
 */
export async function fetchWorkSignals(workId: string): Promise<CategorizedSignalsResponse> {
  const encodedId = encodeURIComponent(workId);
  return request<CategorizedSignalsResponse>(`/api/works/${encodedId}/signals`);
}

/**
 * Multi-field fast autocomplete / search.
 */
export async function searchWorks(query: string, limit: number = 10): Promise<SearchResponse> {
  const searchParams = new URLSearchParams({
    q: query,
    limit: String(limit),
  });
  return request<SearchResponse>(`/api/search?${searchParams.toString()}`);
}
