"""API Schemas for the MPLADS Risk Intelligence & Early Warning Platform.

These schemas define the request parameters and response models for the
presentation/access layer (Stage 6).

Terminology Safety Rules:
- No accusatory/criminal terminology (e.g. 'fraud', 'corrupt', 'guilty').
- All metrics represent verification priority and statistical observations for human review.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from backend.models.schemas import (
    DimensionScoreDetail,
    DataCoverageDetail,
    DependencyGraphComponent,
    EvidenceFamilyContribution,
)


# ==============================================================================
# HEALTH & DIAGNOSTICS
# ==============================================================================

class HealthResponse(BaseModel):
    """Health check and artifact availability diagnostic response."""
    status: str = Field(..., description="API operational status ('healthy' or 'degraded')")
    timestamp: str = Field(..., description="ISO 8601 UTC timestamp of check")
    schema_version: str = Field("1.0.0", description="API contract version")
    artifacts: Dict[str, Dict[str, Any]] = Field(..., description="Status and row counts of required artifacts")
    message: str = Field(..., description="Status summary message")


class ErrorResponse(BaseModel):
    """Standardized API error response."""
    error: str = Field(..., description="Error category code")
    detail: str = Field(..., description="Human-readable explanation of error")
    timestamp: Optional[str] = Field(None, description="ISO timestamp")


# ==============================================================================
# DASHBOARD SUMMARY
# ==============================================================================

class DimensionSummaryStat(BaseModel):
    """Descriptive statistics for a single risk dimension."""
    assessed_count: int
    unassessed_count: int
    mean: float
    median: float
    min: float
    max: float


class DashboardSummaryResponse(BaseModel):
    """Aggregate executive summary for the risk intelligence dashboard."""
    pipeline_version: str
    methodology_reference: str
    timestamp: Optional[str] = None
    total_canonical_works: int
    unique_work_ids: int
    priority_distribution: Dict[str, float]
    priority_bands: Dict[str, int]
    priority_bands_pct: Dict[str, float]
    evidence_strength: Dict[str, int]
    evidence_strength_pct: Dict[str, float]
    data_coverage: Dict[str, int]
    data_coverage_pct: Dict[str, float]
    recommended_actions: Dict[str, int]
    recommended_actions_pct: Dict[str, float]
    dimension_statistics: Dict[str, DimensionSummaryStat]
    ml_observation_present_count: int


# ==============================================================================
# WORK LISTING & FILTERING
# ==============================================================================

class WorkListItem(BaseModel):
    """Summary item in the work listing response."""
    work_id: str
    work_category: Optional[str] = None
    state: Optional[str] = None
    ida: Optional[str] = None
    mp_name: Optional[str] = None
    constituency: Optional[str] = None
    work_description: Optional[str] = None
    work_status: Optional[str] = None
    overall_priority: Optional[float] = None
    priority_band: str
    evidence_strength: str
    data_coverage_pct: float
    financial_score: Optional[float] = None
    compliance_score: Optional[float] = None
    operational_score: Optional[float] = None
    relationship_score: Optional[float] = None
    evidence_score: Optional[float] = None
    recommended_action: str
    active_family_count: int
    effective_independent_count: float
    total_signal_count: int
    ml_observation_present: bool
    source_sanctioned: bool
    source_expenditure: bool
    source_completed: bool


class WorkListResponse(BaseModel):
    """Paginated work listing response."""
    items: List[WorkListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


# ==============================================================================
# WORK RISK PROFILE DETAIL
# ==============================================================================

class WorkMetadata(BaseModel):
    """Canonical master metadata for a work."""
    canonical_work_id: str
    work_category: Optional[str] = None
    state: Optional[str] = None
    ida: Optional[str] = None
    mp_name: Optional[str] = None
    constituency: Optional[str] = None
    work_description: Optional[str] = None
    work_status: Optional[str] = None
    sanction_date: Optional[str] = None
    sanction_amount: Optional[float] = None
    completion_date: Optional[str] = None
    completed_amount: Optional[float] = None
    total_fund_disbursed: Optional[float] = None
    source_sanctioned: bool
    source_expenditure: bool
    source_completed: bool
    evidence_image_available: bool


class LocalizedBenchmarkDetail(BaseModel):
    """Phase 2 demonstration: localized administrative district peer benchmark."""
    work_id: str
    sanction_amount: Optional[float] = None
    state: Optional[str] = None
    ida: Optional[str] = None
    district: Optional[str] = None
    work_category: Optional[str] = None
    peer_level: str  # DISTRICT_CATEGORY, STATE_CATEGORY_FALLBACK, INSUFFICIENT_PEER_DATA
    peer_area: Optional[str] = None
    comparable_works_count: Optional[int] = None
    peer_median: Optional[float] = None
    cost_deviation_percentage: Optional[float] = None
    state_peer_count: Optional[int] = None
    state_peer_median: Optional[float] = None
    state_cost_deviation_percentage: Optional[float] = None
    is_demo_feature: bool = True
    disclaimer: str = "Phase 2 demonstration — does not change current Priority Score"


class WorkRiskResponse(BaseModel):
    """Complete Stage 5B risk intelligence profile and explanation for a work."""
    work_id: str
    metadata: WorkMetadata
    overall_priority: Optional[float] = None
    priority_band: str
    evidence_strength: str
    data_coverage_pct: float
    recommended_action: str
    dimensions: Dict[str, DimensionScoreDetail]
    data_coverage_detail: DataCoverageDetail
    active_substantive_families: List[str]
    effective_independent_count: float
    total_signal_count: int
    ml_observation_present: bool
    dependency_graph_components: List[DependencyGraphComponent]
    contributing_families: Dict[str, EvidenceFamilyContribution]
    top_signals_summary: List[str] = Field(default_factory=list)
    localized_benchmark: Optional[LocalizedBenchmarkDetail] = None


# ==============================================================================
# WORK SIGNALS (DISAGGREGATED)
# ==============================================================================

class SignalDetail(BaseModel):
    """Structured signal item."""
    signal_id: str
    signal_type: str
    category: str
    severity: str
    observed_value: Any
    benchmark_value: Optional[Any] = None
    threshold: Optional[Any] = None
    explanation: str
    source_fields: List[str] = Field(default_factory=list)
    provenance: str


class CategorizedSignalsResponse(BaseModel):
    """Disaggregated signals for a work, cleanly distinguishing deterministic vs ML."""
    work_id: str
    total_signals: int
    deterministic_signals: List[SignalDetail] = Field(default_factory=list)
    ml_statistical_observations: List[SignalDetail] = Field(default_factory=list)
    informational_observations: List[SignalDetail] = Field(default_factory=list)
    data_gap_signals: List[SignalDetail] = Field(default_factory=list)
    signal_counts_by_severity: Dict[str, int] = Field(default_factory=dict)
    signal_counts_by_category: Dict[str, int] = Field(default_factory=dict)


# ==============================================================================
# SEARCH
# ==============================================================================

class SearchResultItem(BaseModel):
    """Lightweight search result item for autocomplete/quick lookup."""
    work_id: str
    work_description: Optional[str] = None
    state: Optional[str] = None
    constituency: Optional[str] = None
    mp_name: Optional[str] = None
    overall_priority: Optional[float] = None
    priority_band: str
    recommended_action: str


class SearchResponse(BaseModel):
    """Search response model."""
    query: str
    total_matches: int
    limit: int
    items: List[SearchResultItem]
