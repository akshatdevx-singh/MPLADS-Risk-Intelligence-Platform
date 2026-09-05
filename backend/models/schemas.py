"""Data schemas and representations for the MPLADS data ingestion pipeline."""

from datetime import date
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class WorkIDExtractionResult(BaseModel):
    """Result of attempting to extract a canonical Work ID from text."""
    original_text: str
    canonical_work_id: Optional[str] = None
    extraction_success: bool = False
    failure_reason: Optional[str] = None


class WorkSanctionedRecord(BaseModel):
    """Normalized record from Works Sanctioned.csv"""
    sr_no: int
    work_category: str
    original_work_field: str
    canonical_work_id: str
    work_id_extraction_success: bool
    state: str
    ida: str
    mp_name: str
    constituency: str
    work_description: str
    recommended_date: Optional[date] = None
    sanction_date: Optional[date] = None
    sanction_amount: Optional[float] = None
    work_status: str


class ExpenditureRecord(BaseModel):
    """Normalized record from Expenditure on Completed and On-going Works as on Date.csv"""
    sr_no: int
    state: str
    work_title: str
    original_work_id_field: str
    canonical_work_id: str
    work_id_extraction_success: bool
    ida: str
    mp_name: str
    constituency: str
    expenditure_date: Optional[date] = None
    vendor_name: str
    payment_status: str
    fund_disbursed_amount: Optional[float] = None


class WorkCompletedRecord(BaseModel):
    """Normalized record from Works Completed.csv"""
    sr_no: int
    work_category: str
    original_work_field: str
    canonical_work_id: str
    work_id_extraction_success: bool
    state: str
    ida: str
    work_description: str
    mp_name: str
    constituency: str
    image_raw_value: str
    evidence_image_available: bool
    completion_date: Optional[date] = None
    amount_disbursed: Optional[float] = None


class MPAllocatedLimitRecord(BaseModel):
    """Normalized record from Allocated Limit for Honble MPs.csv"""
    sr_no: int
    state: str
    mp_name: str
    constituency: str
    allocated_amount: Optional[float] = None


class CalamityConsentRecord(BaseModel):
    """Normalized record from Amount consented for Calamity.csv"""
    sr_no: int
    calamity_type: str
    calamity_name: str
    mp_name: str
    date_of_consent: Optional[date] = None
    consent_amount: Optional[float] = None


class IngestionReport(BaseModel):
    """Ingestion summary for a dataset."""
    dataset_name: str
    total_raw_rows_read: int
    footer_rows_removed: int
    valid_records_count: int
    malformed_rows_count: int
    work_ids_extracted_count: int
    work_id_extraction_success_rate: float
    unique_canonical_work_ids: int
    missing_fields_summary: Dict[str, int] = Field(default_factory=dict)
    date_parsing_errors: int = 0
    amount_parsing_errors: int = 0
    malformed_rows: List[Dict[str, Any]] = Field(default_factory=list)


class MonitoringSignal(BaseModel):
    """Deterministic monitoring signal for an MPLADS work."""
    signal_id: str
    work_id: str
    signal_type: str
    category: str
    severity: str  # INFO, LOW, MEDIUM, HIGH, VERY_HIGH
    observed_value: Any
    benchmark_value: Optional[Any] = None
    threshold: Optional[Any] = None
    explanation: str
    source_fields: List[str]
    provenance: str  # OFFICIAL_SOURCE, DERIVED_FEATURE


class MLAnomalyScore(BaseModel):
    """Unsupervised anomaly score from Isolation Forest.

    This is NOT a fraud probability. It represents the statistical unusualness
    of a work's feature pattern within its cohort.
    """
    work_id: str
    cohort: str                      # "SANCTIONED" or "EXPENDITURE"
    anomaly_score: Optional[float]   # Raw decision_function (more negative = more anomalous)
    model_anomaly_label: Optional[int]  # -1 = anomaly, 1 = normal (native IF output)
    percentile_rank: Optional[float]    # 0 = most anomalous, 100 = least anomalous
    ml_signal_emitted: bool          # True if percentile_rank <= signal_threshold_percentile
    feature_values: Dict[str, float] = Field(default_factory=dict)
    model_version: str
    ml_score_status: str             # "SCORED" or "NOT_SCORABLE"
    ml_score_reason: Optional[str] = None


# ==============================================================================
# STAGE 5B: EVIDENCE FUSION & RISK PROFILE SCHEMAS
# ==============================================================================

class FiredSignalSummary(BaseModel):
    """Summary of a single signal fired for a work within a family."""
    signal_id: str
    signal_type: str
    category: str
    severity: str
    severity_score: float
    reliability: str
    reliability_multiplier: float
    pcd_weight: float
    pcd_contribution: float
    explanation: str


class EvidenceFamilyContribution(BaseModel):
    """Aggregation of fired signals within an evidence family."""
    family_id: str
    dimension: str
    category: str
    fired_signal_count: int
    max_severity: str
    max_severity_score: float
    max_reliability: str
    max_reliability_multiplier: float
    family_score: float
    is_anchor: bool
    multiplier: float
    effective_contribution: float
    fired_signals: List[FiredSignalSummary] = Field(default_factory=list)


class DimensionScoreDetail(BaseModel):
    """Risk dimension evaluation detail."""
    dimension_name: str
    weight: float
    available: bool
    score: Optional[float] = None
    assessable_families: List[str] = Field(default_factory=list)
    contributing_families: List[str] = Field(default_factory=list)


class DataCoverageDetail(BaseModel):
    """5-component data availability breakdown."""
    sanction_data_available: bool
    expenditure_data_available: bool
    completion_data_available: bool
    vendor_data_available: bool
    evidence_data_available: bool
    data_coverage_percentage: float


class DependencyGraphComponent(BaseModel):
    """A connected component in the global evidence-dependency graph."""
    component_id: int
    anchor_family: str
    anchor_score: float
    member_families: List[str]
    multipliers: Dict[str, float]


class RiskProfile(BaseModel):
    """Canonical risk profile for an MPLADS work.
    
    This is an intelligence prioritization metric for human review,
    NOT a determination of fraud, guilt, or criminal intent.
    """
    work_id: str
    canonical_work_id: Optional[str] = None
    overall_priority: Optional[float] = None
    priority_band: str  # LOW, MODERATE, HIGH, SERIOUS, INSUFFICIENT_DATA
    evidence_strength: str  # NONE, LIMITED, MODERATE, STRONG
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


class RiskProfileDetail(BaseModel):
    """Full structured explanation for a canonical work's risk profile."""
    work_id: str
    overall_priority: Optional[float] = None
    priority_band: str
    evidence_strength: str
    data_coverage_pct: float
    recommended_action: str
    dimensions: Dict[str, DimensionScoreDetail]
    data_coverage_detail: DataCoverageDetail
    active_substantive_families: List[str]
    effective_independent_count: float
    dependency_graph_components: List[DependencyGraphComponent]
    contributing_families: Dict[str, EvidenceFamilyContribution]
    ml_observation_present: bool
    ml_observation_detail: Optional[Dict[str, Any]] = None
    top_signals_summary: List[str] = Field(default_factory=list)


