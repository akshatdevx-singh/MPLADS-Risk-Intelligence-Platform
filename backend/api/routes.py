"""FastAPI Route Handlers for the MPLADS Risk Intelligence API.

This module provides the presentation/access endpoints specified in Stage 6:
- GET /api/health: Service status and artifact row counts
- GET /api/dashboard/summary: Aggregate dashboard summary statistics
- GET /api/works: Paginated, multi-filter work listing
- GET /api/works/{work_id}/risk: Comprehensive Stage 5B work risk profile and explanation
- GET /api/works/{work_id}/signals: Disaggregated Stage 3 monitoring & Stage 4B ML signals
- GET /api/search: Multi-field search for autocomplete and navigation
"""

from typing import Optional
from fastapi import APIRouter, Query, Path, HTTPException
from backend.models.api_schemas import (
    HealthResponse,
    DashboardSummaryResponse,
    WorkListResponse,
    WorkRiskResponse,
    CategorizedSignalsResponse,
    SearchResponse,
    LocalizedBenchmarkDetail,
)
from backend.services.risk_repository import repository

router = APIRouter(prefix="/api", tags=["Risk Intelligence"])


# ==============================================================================
# HEALTH & DIAGNOSTICS
# ==============================================================================

@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check and artifact availability",
    description="Returns service status, row counts of loaded artifacts, and schema version."
)
def get_health():
    """Health check endpoint. Returns 503 if required artifacts are not ready."""
    status_data = repository.get_health_status()
    if status_data["status"] != "healthy":
        raise HTTPException(
            status_code=503,
            detail=status_data.get("message", "Service degraded or artifacts unavailable")
        )
    return status_data


# ==============================================================================
# DASHBOARD SUMMARY
# ==============================================================================

@router.get(
    "/dashboard/summary",
    response_model=DashboardSummaryResponse,
    summary="Executive Dashboard Summary",
    description="Returns aggregate statistics from frozen Stage 5B outputs for the executive dashboard."
)
def get_dashboard_summary():
    """Consumes existing Stage 5B summary artifact."""
    return repository.get_dashboard_summary()


# ==============================================================================
# WORK LISTING & FILTERING
# ==============================================================================

@router.get(
    "/works",
    response_model=WorkListResponse,
    summary="List and filter canonical works",
    description="Returns paginated, multi-filter work listing with deterministic sorting."
)
def list_works(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Number of items per page (max 100)"),
    priority_band: Optional[str] = Query(None, description="Filter by priority band (LOW, MODERATE, HIGH, SERIOUS)"),
    evidence_strength: Optional[str] = Query(None, description="Filter by evidence strength (NONE, LIMITED, MODERATE, STRONG)"),
    recommended_action: Optional[str] = Query(None, description="Filter by recommended action"),
    minimum_priority: Optional[float] = Query(None, ge=0.0, le=100.0, description="Minimum overall priority (0-100)"),
    maximum_priority: Optional[float] = Query(None, ge=0.0, le=100.0, description="Maximum overall priority (0-100)"),
    state: Optional[str] = Query(None, description="Filter by state (case-insensitive substring)"),
    constituency: Optional[str] = Query(None, description="Filter by constituency (case-insensitive substring)"),
    mp_name: Optional[str] = Query(None, description="Filter by MP name (case-insensitive substring)"),
    work_status: Optional[str] = Query(None, description="Filter by work status"),
    work_category: Optional[str] = Query(None, description="Filter by work category"),
    source_sanctioned: Optional[bool] = Query(None, description="Filter by sanction record availability"),
    source_expenditure: Optional[bool] = Query(None, description="Filter by expenditure record availability"),
    source_completed: Optional[bool] = Query(None, description="Filter by completion record availability"),
    ml_observation_present: Optional[bool] = Query(None, description="Filter works with ML statistical observation present"),
    minimum_coverage: Optional[float] = Query(None, ge=0.0, le=100.0, description="Minimum data coverage percentage"),
    maximum_coverage: Optional[float] = Query(None, ge=0.0, le=100.0, description="Maximum data coverage percentage"),
    search: Optional[str] = Query(None, description="Search term matching work ID, description, MP, constituency, or state"),
    sort_by: str = Query("priority_desc", description="Sorting field (priority_desc, priority_asc, evidence_strength_desc, coverage_desc, coverage_asc, work_id_asc)"),
):
    """Executes multi-parameter deterministic query over canonical works."""
    return repository.get_works(
        page=page,
        page_size=page_size,
        priority_band=priority_band,
        evidence_strength=evidence_strength,
        recommended_action=recommended_action,
        minimum_priority=minimum_priority,
        maximum_priority=maximum_priority,
        state=state,
        constituency=constituency,
        mp_name=mp_name,
        work_status=work_status,
        work_category=work_category,
        source_sanctioned=source_sanctioned,
        source_expenditure=source_expenditure,
        source_completed=source_completed,
        ml_observation_present=ml_observation_present,
        minimum_coverage=minimum_coverage,
        maximum_coverage=maximum_coverage,
        search=search,
        sort_by=sort_by,
    )


# ==============================================================================
# WORK RISK PROFILE DETAIL
# ==============================================================================

@router.get(
    "/works/{work_id:path}/risk",
    response_model=WorkRiskResponse,
    summary="Work Risk Intelligence Profile",
    description="Returns complete Stage 5B risk intelligence profile, 5 dimensions, and structured explanation."
)
def get_work_risk(
    work_id: str = Path(..., description="Canonical Work ID (e.g. WS/MP005/2024-2025/145074)"),
):
    """Fetches full risk profile and explanation for a canonical work."""
    return repository.get_work_risk(work_id)


@router.get(
    "/works/{work_id:path}/local-benchmark",
    response_model=LocalizedBenchmarkDetail,
    summary="Phase 2 Demonstration: Localized Administrative District Peer Benchmark",
    description="Returns experimental localized administrative district peer benchmark (Phase 2 demonstration)."
)
def get_localized_benchmark(
    work_id: str = Path(..., description="Canonical Work ID"),
):
    """Returns localized administrative district benchmark for a canonical work."""
    return repository.get_localized_benchmark(work_id)


# ==============================================================================
# WORK SIGNALS (DISAGGREGATED)
# ==============================================================================

@router.get(
    "/works/{work_id:path}/signals",
    response_model=CategorizedSignalsResponse,
    summary="Work Signals Breakdown",
    description="Returns disaggregated Stage 3 monitoring signals and Stage 4B ML observation signals."
)
def get_work_signals(
    work_id: str = Path(..., description="Canonical Work ID"),
):
    """Fetches separated signals for a canonical work."""
    return repository.get_work_signals(work_id)


# ==============================================================================
# SEARCH
# ==============================================================================

@router.get(
    "/search",
    response_model=SearchResponse,
    summary="Global work search",
    description="Lightweight search for navigation and autocomplete across canonical work identifiers and metadata."
)
def search_works(
    q: str = Query(..., min_length=1, description="Search query string"),
    limit: int = Query(10, ge=1, le=50, description="Maximum matches to return"),
):
    """Searches canonical works by work ID, description, MP, constituency, or state."""
    return repository.search_works(q=q, limit=limit)
