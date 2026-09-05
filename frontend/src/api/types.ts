/**
 * TypeScript API Types for MPLADS Risk Intelligence & Early Warning Platform.
 * 
 * Strictly mirrors the Stage 6 FastAPI API schemas:
 * - backend/models/api_schemas.py
 * - backend/models/schemas.py
 * 
 * Non-negotiable safety rules:
 * - No accusatory terminology (fraud, criminal, corrupt, guilty).
 * - All metrics represent intelligence prioritization and statistical observations.
 */

// ==============================================================================
// HEALTH & DIAGNOSTICS
// ==============================================================================

export interface ArtifactInfo {
  available: boolean;
  rows?: number;
  keys?: number;
  path?: string;
}

export interface HealthResponse {
  status: 'healthy' | 'degraded';
  timestamp: string;
  schema_version: string;
  artifacts: Record<string, ArtifactInfo>;
  message: string;
}

export interface ApiError {
  error?: string;
  detail: string;
  timestamp?: string;
  status?: number;
}

// ==============================================================================
// DASHBOARD SUMMARY
// ==============================================================================

export interface DimensionSummaryStat {
  assessed_count: number;
  unassessed_count: number;
  mean: number;
  median: number;
  min: number;
  max: number;
}

export interface DashboardSummaryResponse {
  pipeline_version: string;
  methodology_reference: string;
  timestamp?: string;
  total_canonical_works: number;
  unique_work_ids: number;
  priority_distribution: Record<string, number>;
  priority_bands: Record<string, number>;
  priority_bands_pct: Record<string, number>;
  evidence_strength: Record<string, number>;
  evidence_strength_pct: Record<string, number>;
  data_coverage: Record<string, number>;
  data_coverage_pct: Record<string, number>;
  recommended_actions: Record<string, number>;
  recommended_actions_pct: Record<string, number>;
  dimension_statistics: Record<string, DimensionSummaryStat>;
  ml_observation_present_count: number;
}

// ==============================================================================
// WORK LISTING & FILTERING
// ==============================================================================

export interface WorkListItem {
  work_id: string;
  work_category?: string | null;
  state?: string | null;
  ida?: string | null;
  mp_name?: string | null;
  constituency?: string | null;
  work_description?: string | null;
  work_status?: string | null;
  overall_priority?: number | null;
  priority_band: 'LOW' | 'MODERATE' | 'HIGH' | 'SERIOUS' | 'INSUFFICIENT_DATA';
  evidence_strength: 'NONE' | 'LIMITED' | 'MODERATE' | 'STRONG';
  data_coverage_pct: number;
  financial_score?: number | null;
  compliance_score?: number | null;
  operational_score?: number | null;
  relationship_score?: number | null;
  evidence_score?: number | null;
  recommended_action: string;
  active_family_count: number;
  effective_independent_count: number;
  total_signal_count: number;
  ml_observation_present: boolean;
  source_sanctioned: boolean;
  source_expenditure: boolean;
  source_completed: boolean;
}

export interface WorkListResponse {
  items: WorkListItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface WorkFilterParams {
  page?: number;
  page_size?: number;
  priority_band?: string;
  evidence_strength?: string;
  recommended_action?: string;
  minimum_priority?: number;
  maximum_priority?: number;
  state?: string;
  constituency?: string;
  mp_name?: string;
  work_status?: string;
  work_category?: string;
  source_sanctioned?: boolean;
  source_expenditure?: boolean;
  source_completed?: boolean;
  ml_observation_present?: boolean;
  minimum_coverage?: number;
  maximum_coverage?: number;
  search?: string;
  sort_by?: string;
}

// ==============================================================================
// WORK RISK PROFILE DETAIL
// ==============================================================================

export interface WorkMetadata {
  canonical_work_id: string;
  work_category?: string | null;
  state?: string | null;
  ida?: string | null;
  mp_name?: string | null;
  constituency?: string | null;
  work_description?: string | null;
  work_status?: string | null;
  sanction_date?: string | null;
  sanction_amount?: number | null;
  completion_date?: string | null;
  completed_amount?: number | null;
  total_fund_disbursed?: number | null;
  source_sanctioned: boolean;
  source_expenditure: boolean;
  source_completed: boolean;
  evidence_image_available: boolean;
}

export interface DimensionScoreDetail {
  dimension_name: string;
  weight: number;
  available: boolean;
  score?: number | null;
  assessable_families: string[];
  contributing_families: string[];
}

export interface DataCoverageDetail {
  sanction_data_available: boolean;
  expenditure_data_available: boolean;
  completion_data_available: boolean;
  vendor_data_available: boolean;
  evidence_data_available: boolean;
  data_coverage_percentage: number;
}

export interface DependencyGraphComponent {
  component_id: number;
  anchor_family: string;
  anchor_score: number;
  member_families: string[];
  multipliers: Record<string, number>;
}

export interface FiredSignalSummary {
  signal_id: string;
  signal_type: string;
  category: string;
  severity: string;
  severity_score: number;
  reliability: string;
  reliability_multiplier: number;
  pcd_weight: number;
  pcd_contribution: number;
  explanation: string;
}

export interface EvidenceFamilyContribution {
  family_id: string;
  dimension: string;
  category: string;
  fired_signal_count: number;
  max_severity: string;
  max_severity_score: number;
  max_reliability: string;
  max_reliability_multiplier: number;
  family_score: number;
  is_anchor: boolean;
  multiplier: number;
  effective_contribution: number;
  fired_signals: FiredSignalSummary[];
}

export interface LocalizedBenchmarkDetail {
  work_id: string;
  sanction_amount?: number | null;
  state?: string | null;
  ida?: string | null;
  district?: string | null;
  work_category?: string | null;
  peer_level: 'DISTRICT_CATEGORY' | 'STATE_CATEGORY_FALLBACK' | 'INSUFFICIENT_PEER_DATA';
  peer_area?: string | null;
  comparable_works_count?: number | null;
  peer_median?: number | null;
  cost_deviation_percentage?: number | null;
  state_peer_count?: number | null;
  state_peer_median?: number | null;
  state_cost_deviation_percentage?: number | null;
  is_demo_feature: boolean;
  disclaimer: string;
}

export interface WorkRiskResponse {
  work_id: string;
  metadata: WorkMetadata;
  overall_priority?: number | null;
  priority_band: 'LOW' | 'MODERATE' | 'HIGH' | 'SERIOUS' | 'INSUFFICIENT_DATA';
  evidence_strength: 'NONE' | 'LIMITED' | 'MODERATE' | 'STRONG';
  data_coverage_pct: number;
  recommended_action: string;
  dimensions: Record<string, DimensionScoreDetail>;
  data_coverage_detail: DataCoverageDetail;
  active_substantive_families: string[];
  effective_independent_count: number;
  total_signal_count: number;
  ml_observation_present: boolean;
  dependency_graph_components: DependencyGraphComponent[];
  contributing_families: Record<string, EvidenceFamilyContribution>;
  top_signals_summary: string[];
  localized_benchmark?: LocalizedBenchmarkDetail | null;
}

// ==============================================================================
// WORK SIGNALS (DISAGGREGATED)
// ==============================================================================

export interface SignalDetail {
  signal_id: string;
  signal_type: string;
  category: string;
  severity: 'INFO' | 'LOW' | 'MEDIUM' | 'HIGH' | 'VERY_HIGH';
  observed_value: any;
  benchmark_value?: any;
  threshold?: any;
  explanation: string;
  source_fields: string[];
  provenance: string;
}

export interface CategorizedSignalsResponse {
  work_id: string;
  total_signals: number;
  deterministic_signals: SignalDetail[];
  ml_statistical_observations: SignalDetail[];
  informational_observations: SignalDetail[];
  data_gap_signals: SignalDetail[];
  signal_counts_by_severity: Record<string, number>;
  signal_counts_by_category: Record<string, number>;
}

// ==============================================================================
// SEARCH
// ==============================================================================

export interface SearchResultItem {
  work_id: string;
  work_description?: string | null;
  state?: string | null;
  constituency?: string | null;
  mp_name?: string | null;
  overall_priority?: number | null;
  priority_band: string;
  recommended_action: string;
}

export interface SearchResponse {
  query: string;
  total_matches: number;
  limit: number;
  items: SearchResultItem[];
}
