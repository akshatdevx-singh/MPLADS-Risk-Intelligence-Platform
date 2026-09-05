import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import {
  fetchHealth,
  fetchDashboardSummary,
  fetchWorks,
  fetchWorkRisk,
  fetchWorkSignals,
  searchWorks,
  RiskApiClientError,
} from '../api/client';

describe('API Client', () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    vi.restoreAllMocks();
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  it('fetchHealth successfully returns health data', async () => {
    const mockData = {
      status: 'healthy',
      timestamp: '2026-09-04T12:00:00Z',
      schema_version: '1.0.0',
      artifacts: { 'works_master.csv': { available: true, rows: 26081 } },
      message: 'All artifacts operational',
    };

    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockData,
    });

    const result = await fetchHealth();
    expect(result.status).toBe('healthy');
    expect(result.artifacts['works_master.csv'].rows).toBe(26081);
  });

  it('fetchDashboardSummary correctly returns aggregate distribution', async () => {
    const mockSummary = {
      pipeline_version: 'v1.0.0',
      methodology_reference: 'Stage 5A v1.2',
      total_canonical_works: 26081,
      unique_work_ids: 26081,
      priority_distribution: {},
      priority_bands: { LOW: 11914, MODERATE: 10401, HIGH: 3435, SERIOUS: 331 },
      priority_bands_pct: {},
      evidence_strength: {},
      evidence_strength_pct: {},
      data_coverage: {},
      data_coverage_pct: {},
      recommended_actions: {},
      recommended_actions_pct: {},
      dimension_statistics: {},
      ml_observation_present_count: 2647,
    };

    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => mockSummary,
    });

    const result = await fetchDashboardSummary();
    expect(result.total_canonical_works).toBe(26081);
    expect(result.priority_bands['SERIOUS']).toBe(331);
    expect(result.ml_observation_present_count).toBe(2647);
  });

  it('fetchWorks constructs proper query parameters', async () => {
    let capturedUrl = '';
    global.fetch = vi.fn().mockImplementation((url: string) => {
      capturedUrl = url;
      return Promise.resolve({
        ok: true,
        json: async () => ({ items: [], total: 0, page: 1, page_size: 20, total_pages: 0 }),
      });
    });

    await fetchWorks({
      page: 2,
      page_size: 50,
      priority_band: 'SERIOUS',
      evidence_strength: 'STRONG',
      ml_observation_present: true,
      sort_by: 'priority_desc',
    });

    expect(capturedUrl).toContain('page=2');
    expect(capturedUrl).toContain('page_size=50');
    expect(capturedUrl).toContain('priority_band=SERIOUS');
    expect(capturedUrl).toContain('evidence_strength=STRONG');
    expect(capturedUrl).toContain('ml_observation_present=true');
    expect(capturedUrl).toContain('sort_by=priority_desc');
  });

  it('fetchWorkRisk properly encodes work ID with slashes', async () => {
    let capturedUrl = '';
    global.fetch = vi.fn().mockImplementation((url: string) => {
      capturedUrl = url;
      return Promise.resolve({
        ok: true,
        json: async () => ({ work_id: 'WS/MP18058/2025-2026/161044' }),
      });
    });

    await fetchWorkRisk('WS/MP18058/2025-2026/161044');
    expect(capturedUrl).toContain(encodeURIComponent('WS/MP18058/2025-2026/161044'));
  });

  it('handles 503 error safely without leaking internal file paths', async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 503,
      statusText: 'Service Unavailable',
      json: async () => ({
        detail: 'Risk intelligence service unavailable: Artifact data/features/risk_profiles.csv not found',
      }),
    });

    await expect(fetchHealth()).rejects.toThrow(RiskApiClientError);
    try {
      await fetchHealth();
    } catch (err: any) {
      expect(err.status).toBe(503);
      // Safe message must not contain filesystem paths
      expect(err.message).not.toContain('data/features/risk_profiles.csv');
      expect(err.message).toContain('Risk intelligence service is temporarily unavailable');
    }
  });

  it('handles network disconnection gracefully', async () => {
    global.fetch = vi.fn().mockRejectedValue(new Error('Failed to fetch'));

    try {
      await fetchDashboardSummary();
    } catch (err: any) {
      expect(err).toBeInstanceOf(RiskApiClientError);
      expect(err.status).toBe(0);
      expect(err.message).toContain('Unable to reach Risk Intelligence API service');
    }
  });
});
