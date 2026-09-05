# STAGE 6 — RISK INTELLIGENCE API & BACKEND SERVICE LAYER SPECIFICATION

**Project:** SIH 2026 — MPLADS Risk Intelligence & Early Warning Platform  
**Stage:** Stage 6 (Presentation & Access Layer)  
**Status:** PRODUCTION READY / VERIFIED  
**Reference Date:** 2026-09-04  

---

## 1. Executive Summary & Core Positioning

Stage 6 implements the **Presentation & Access Layer (FastAPI)** for the MPLADS Risk Intelligence & Early Warning Platform.

### Core Product Positioning
> **"We are not replacing eSAKSHI. We are making eSAKSHI intelligent."**

The platform is decision-support software for district collectors, state authorities, and central ministries. It provides transparency, verification priority, and early anomaly detection over authorized public MPLADS records.

### Immutable Safety & Non-Defamation Mandate
The API presentation layer strictly adheres to the following principles:
- **No Determinations of Guilt**: The system identifies *anomalies, statistical observations, potential risk indicators, compliance deviations, and verification priorities*. It **never** determines fraud, corruption, criminal intent, or guilt.
- **Prohibited Accusatory Language**: The API never outputs terms such as `"fraud"`, `"fraudulent"`, `"corrupt"`, `"criminal"`, `"guilty"`, or `"embezzlement"` in user-facing responses.
- **Decision Support Only**: Human review and physical verification remain mandatory before any administrative or legal action.

---

## 2. Architecture & Data Flow

The API is strictly a **presentation and access layer**. It consumes pre-computed, verified Stage 1–5B artifacts from `data/features/` and does **not** recalculate risk scores, duplicate fusion formulas, or re-run machine learning models.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        FastAPI Web Application                          │
│                            (backend/main.py)                            │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
         ┌───────────────────────────┴───────────────────────────┐
         │                                                       │
         ▼                                                       ▼
┌──────────────────┐                                   ┌──────────────────┐
│   API Routers    │                                   │   Health Check   │
│   (backend/api)  │                                   │  GET /api/health │
└────────┬─────────┘                                   └──────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       RiskIntelligenceRepository                        │
│                  (backend/services/risk_repository.py)                  │
│                                                                         │
│  Validated at Startup (Lifespan Context Manager):                       │
│  - works_master.csv (26,081 rows)                                       │
│  - monitoring_signals.csv (47,236 rows)                                 │
│  - ml_anomaly_signals.csv (2,668 rows)                                  │
│  - risk_profiles.csv (26,081 rows)                                      │
│  - risk_profiles_detail.json (26,081 keys)                              │
│  - risk_profile_summary.json                                            │
│                                                                         │
│  In-Memory Indexed Access:                                              │
│  - master_by_id: Dict[str, dict]                                        │
│  - risk_by_id: Dict[str, dict]                                          │
│  - detail_by_id: Dict[str, dict]                                        │
│  - monitoring_signals_by_id: Dict[str, List[dict]]                      │
│  - ml_signals_by_id: Dict[str, List[dict]]                              │
│  - summary_cache: dict                                                  │
│  - unified_df: pd.DataFrame (Indexed for multi-filter and sort)         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Detailed Endpoint Specifications

### 3.1 Health & Diagnostics
- **Endpoint**: `GET /api/health`
- **Purpose**: Liveness, readiness, and artifact reconciliation diagnostics.
- **Response Model**: `HealthResponse`
- **Output Sample**:
  ```json
  {
    "status": "healthy",
    "timestamp": "2026-09-04T15:58:28.985264+00:00",
    "schema_version": "1.0.0",
    "artifacts": {
      "works_master.csv": {"available": true, "rows": 26081},
      "monitoring_signals.csv": {"available": true, "rows": 47236},
      "ml_anomaly_signals.csv": {"available": true, "rows": 2668},
      "risk_profiles.csv": {"available": true, "rows": 26081},
      "risk_profiles_detail.json": {"available": true, "keys": 26081},
      "risk_profile_summary.json": {"available": true}
    },
    "message": "All risk intelligence artifacts loaded and indexed successfully."
  }
  ```
- **Error Behavior**: Returns `503 Service Unavailable` if any required artifact is missing or corrupted.

### 3.2 Dashboard Summary
- **Endpoint**: `GET /api/dashboard/summary`
- **Purpose**: Provides aggregate risk intelligence statistics for the executive dashboard.
- **Response Model**: `DashboardSummaryResponse`
- **Data Source**: Consumes frozen `risk_profile_summary.json`.
- **Key Metrics Returned**:
  - `total_canonical_works`: 26,081
  - `priority_bands`: LOW (11,914), MODERATE (10,401), HIGH (3,435), SERIOUS (331)
  - `evidence_strength`: NONE (143), LIMITED (9,749), MODERATE (12,277), STRONG (3,912)
  - `ml_observation_present_count`: 2,086 works
  - `dimension_statistics`: Descriptive statistics (mean, median, min, max, assessed count) for Financial, Compliance, Operational, Relationship, and Evidence.

### 3.3 Work Listing & Query Engine
- **Endpoint**: `GET /api/works`
- **Purpose**: Filtered, paginated, and deterministically sorted listing of works.
- **Response Model**: `WorkListResponse`
- **Supported Parameters (Combining with AND Semantics)**:
  - `page` (int $\ge 1$, default 1)
  - `page_size` (int $1 \le \text{page\_size} \le 100$, default 20)
  - `priority_band` (`LOW`, `MODERATE`, `HIGH`, `SERIOUS`)
  - `evidence_strength` (`NONE`, `LIMITED`, `MODERATE`, `STRONG`)
  - `recommended_action` (matching frozen Stage 5B actions)
  - `minimum_priority`, `maximum_priority` (float in $[0.0, 100.0]$)
  - `state`, `constituency`, `mp_name` (case-insensitive substring)
  - `work_status`, `work_category` (case-insensitive substring)
  - `source_sanctioned`, `source_expenditure`, `source_completed` (boolean)
  - `ml_observation_present` (boolean)
  - `minimum_coverage`, `maximum_coverage` (float in $[0.0, 100.0]$)
  - `search` (case-insensitive search across ID, description, MP, constituency, state)
  - `sort_by` (`priority_desc` [default], `priority_asc`, `evidence_strength_desc`, `coverage_desc`, `coverage_asc`, `work_id_asc`)
- **Deterministic Tie-Breaking**: All sorting orders append `canonical_work_id` as the final tie-breaker to prevent unstable pagination.

### 3.4 Work Risk Profile & Detailed Explanation
- **Endpoint**: `GET /api/works/{work_id}/risk`
- **Purpose**: Full drilldown into a single work's multi-dimensional risk profile and explainability model.
- **Response Model**: `WorkRiskResponse`
- **Key Fields**:
  - `metadata`: Work category, state, MP name, constituency, work description, sanction/completion dates and amounts.
  - `overall_priority`: Combined score in $[0.0, 100.0]$
  - `priority_band`: Categorical risk band
  - `evidence_strength`: Independent corroboration level
  - `dimensions`: All 5 dimensions with assessability status, weights, and scores
  - `data_coverage_detail`: 5-part data availability breakdown
  - `dependency_graph_components`: Authoritative global connected components, anchors, and multipliers
  - `contributing_families`: Intra-family PCD aggregation, anchor status, and effective risk contribution
  - `top_signals_summary`: Top signals explaining the risk profile
- **Error Behavior**: Returns `404 Not Found` if `work_id` is invalid.

### 3.5 Disaggregated Work Signals
- **Endpoint**: `GET /api/works/{work_id}/signals`
- **Purpose**: Returns all fired signals for a work, cleanly distinguishing deterministic rule-based signals from ML statistical observations.
- **Response Model**: `CategorizedSignalsResponse`
- **Categorization**:
  - `deterministic_signals`: Stage 3 substantive rule violations (`SANCTION_DELAY_OBSERVATION`, `PEER_COST_DEVIATION`, `EXPENDITURE_WITHOUT_COMPLETION`, etc.)
  - `ml_statistical_observations`: Stage 4B Isolation Forest unsupervised anomaly signals (`ML_ANOMALY_SCORE`)
  - `informational_observations`: Informational signals (`SAME_DAY_SANCTION_OBSERVATION`)
  - `data_gap_signals`: Documentation completeness gaps (`EVIDENCE_IMAGE_UNAVAILABLE`, `MISSING_DESCRIPTION`)
  - `signal_counts_by_severity` and `signal_counts_by_category`

### 3.6 Global Search
- **Endpoint**: `GET /api/search`
- **Purpose**: Fast autocomplete and lookup across canonical work identifiers and metadata.
- **Parameters**: `q` (query string), `limit` (max matches, default 10, max 50).
- **Response Model**: `SearchResponse`

---

## 4. In-Memory Indexing & Performance Strategy

Reading 26,081 rows of CSV and multi-megabyte JSON files on every API request would introduce prohibitive latency. Stage 6 implements an in-memory repository pattern:

1. **One-Time Startup Validation**:
   On FastAPI startup (lifespan event), `RiskIntelligenceRepository` validates all 6 required artifacts. If any artifact is missing or corrupted, the service enters degraded mode and rejects requests with `503 Service Unavailable`.
2. **Indexed Key-Value Lookup**:
   Single-work endpoints (`/risk` and `/signals`) resolve in $\mathcal{O}(1)$ time via Python dictionaries keyed by `canonical_work_id`.
3. **Unified Filter Frame**:
   A joined, typed Pandas DataFrame (`unified_df`) is maintained in memory for multi-field filtering and deterministic sorting, allowing complex filter combinations to execute in milliseconds.

---

## 5. Verification & Test Suite Summary

A comprehensive test suite of 32 enforceable tests was implemented in [`backend/tests/test_risk_api.py`](file:///c:/Users/user/Desktop/MPLAD/backend/tests/test_risk_api.py):

| Test ID | Test Name | Target Verified | Status |
|---|---|---|:---:|
| **T01** | `test_t01_health_endpoint_works` | Health returns 200, status=healthy, version=1.0.0 | ✅ PASS |
| **T02** | `test_t02_artifact_row_counts_are_correct` | Exact row counts: 26,081 / 47,236 / 2,668 / 26,081 | ✅ PASS |
| **T03** | `test_t03_dashboard_total_works` | Dashboard total canonical works == 26,081 | ✅ PASS |
| **T04** | `test_t04_dashboard_priority_counts_reconcile` | Priority bands reconcile exactly: LOW (11,914), MODERATE (10,401), HIGH (3,435), SERIOUS (331) | ✅ PASS |
| **T05** | `test_t05_dashboard_evidence_strength_counts_reconcile` | Evidence strength sums to 26,081 (NONE: 143, LIMITED: 9,749, MODERATE: 12,277, STRONG: 3,912) | ✅ PASS |
| **T06** | `test_t06_dashboard_coverage_counts_reconcile` | Coverage distribution sums to 26,081 | ✅ PASS |
| **T07** | `test_t07_work_listing_returns_valid_pagination` | Pagination envelope, page_size, total_pages formula | ✅ PASS |
| **T08** | `test_t08_page_results_are_deterministic` | Repeat requests return identical ordered JSON | ✅ PASS |
| **T09** | `test_t09_known_work_id_returns_200` | Valid canonical work returns 200 OK | ✅ PASS |
| **T10** | `test_t10_unknown_work_id_returns_404` | Bogus work ID returns 404 Not Found | ✅ PASS |
| **T11** | `test_t11_risk_profile_work_id_matches_requested` | Returned profile matches requested canonical ID | ✅ PASS |
| **T12** | `test_t12_risk_profile_contains_all_five_dimensions` | All 5 dimensions present with scores and availability | ✅ PASS |
| **T13** | `test_t13_risk_profile_contains_coverage` | 5-part data coverage detail present | ✅ PASS |
| **T14** | `test_t14_risk_profile_contains_recommended_action` | Action belongs to approved Stage 5B action set | ✅ PASS |
| **T15** | `test_t15_signals_endpoint_returns_only_work_signals` | Only signals belonging to requested work returned | ✅ PASS |
| **T16** | `test_t16_ml_observation_distinguishable_from_deterministic` | ML anomaly observations distinctly separated | ✅ PASS |
| **T17** | `test_t17_filters_actually_filter_results` | `priority_band=HIGH` filters to exactly 3,435 works | ✅ PASS |
| **T18** | `test_t18_combined_filters_use_and_semantics` | Multi-field filtering combines with AND semantics | ✅ PASS |
| **T19** | `test_t19_priority_sorting_is_deterministic` | `priority_desc` returns non-increasing order | ✅ PASS |
| **T20** | `test_t20_canonical_work_id_tie_breaker` | Deterministic tie-breaking on identical priorities | ✅ PASS |
| **T21** | `test_t21_search_returns_valid_canonical_works` | Search results belong to canonical master dataset | ✅ PASS |
| **T22** | `test_t22_no_fabricated_work_ids` | Zero fabricated IDs across all API listings | ✅ PASS |
| **T23** | `test_t23_api_never_exposes_accusatory_terminology` | Zero occurrences of prohibited terms in responses | ✅ PASS |
| **T24** | `test_t24_missing_artifact_produces_explicit_503` | Uninitialized repository raises clean 503 error | ✅ PASS |
| **T25** | `test_t25_stage_3_artifacts_unchanged` | SHA-256 hash match: `monitoring_signals.csv` | ✅ PASS |
| **T26** | `test_t26_stage_4b_artifacts_unchanged` | SHA-256 hash match: `ml_anomaly_signals.csv` | ✅ PASS |
| **T27** | `test_t27_stage_5b_risk_profiles_unchanged` | SHA-256 hash match: `risk_profiles.csv` | ✅ PASS |
| **T28** | `test_t28_returned_risk_values_within_expected_ranges` | Priority and dimensions within $[0.0, 100.0]$ | ✅ PASS |
| **T29** | `test_t29_coverage_values_remain_valid` | Coverage percentage within $[0.0, 100.0]$ | ✅ PASS |
| **T30** | `test_t30_endpoint_response_schemas_validate` | All endpoints validate against Pydantic models | ✅ PASS |
| **T31** | `test_t31_api_risk_values_exactly_match_frozen_stage_5b` | Exact field-level reconciliation against Stage 5B CSV | ✅ PASS |
| **T32** | `test_t32_runtime_api_execution_immutability` | Runtime API traffic leaves all artifact hashes untouched | ✅ PASS |

**Full Project Test Suite Result**:
```powershell
pytest backend/tests/
======================= 171 passed, 1 warning in 39.10s =======================
```
- `backend/tests/test_evidence_fusion.py`: 43 passed
- `backend/tests/test_ingestion.py`: 19 passed
- `backend/tests/test_isolation_forest.py`: 31 passed
- `backend/tests/test_master_builder.py`: 18 passed
- `backend/tests/test_monitoring_engine.py`: 28 passed
- `backend/tests/test_risk_api.py`: 32 passed
**Total: 171 passed, 0 failed, 0 errors.**

---

## 6. Immutability Verification

Before and after the implementation and runtime execution of Stage 6, SHA-256 cryptographic hashes were computed across all frozen baseline artifacts:

| Stage | Artifact Path | SHA-256 Hash | Integrity Verified |
|---|---|---|:---:|
| **Stage 3** | `backend/services/monitoring_engine.py` | `627969ebf9af72eaefd0aec60468ac2840946d3e815b3c478abc0e4277522080` | ✅ UNTOUCHED |
| **Stage 3** | `backend/tests/test_monitoring_engine.py` | `402426018f1fb210f1ba8deaf845e7a8473895a99bd2327ba15421466882ea66` | ✅ UNTOUCHED |
| **Stage 3** | `data/features/monitoring_signals.csv` | `353a762ec665d02d2de50e92ce1111648c1cc7333dfae0d8e7bd75e3a452420e` | ✅ UNTOUCHED |
| **Stage 4B** | `ml/isolation_forest.py` | `70370dfac6c839da8e8e4633074addccf53064f6509f225d4a83a33148578764` | ✅ UNTOUCHED |
| **Stage 4B** | `data/features/ml_anomaly_signals.csv` | `4b3dff77bc0ad3b2b353e7bcf28a160ef0e0c6618eecfc320b9c5dd81252d4c4` | ✅ UNTOUCHED |
| **Stage 4B** | `data/features/ml_anomaly_scores.csv` | `a7820aea16a91c557e359f339b0e07e10dc486beed45a63b9d0c395f43606c19` | ✅ UNTOUCHED |
| **Stage 4B** | `data/features/ml_training_profile.json` | `8d10efbf13c4a61a36089a70a5404b1e0903a7d93eb0e31e33bca91bc0737d3a` | ✅ UNTOUCHED |
| **Stage 4B** | `ml/artifacts/isolation_forest_sanctioned.joblib` | `222981be2df3e89d032437a81db483473b14a6c4613f4cdc698be4f9dfdd45ff` | ✅ UNTOUCHED |
| **Stage 4B** | `ml/artifacts/isolation_forest_expenditure.joblib` | `1fb8a9262355055c593d3e6156c2f4dea3c58f4049c37d4bfde21f17eb833e91` | ✅ UNTOUCHED |
| **Stage 2** | `data/features/works_master.csv` | `44bfa34148c9276a2ee27e91db3c20e1341d3b9c2ff7f2311777f01684f23ab0` | ✅ UNTOUCHED |
| **Stage 5B** | `data/features/risk_profiles.csv` | `07448599e209c82a1746417066cc5aec56a12896311e1a3b233dd8da6c5e105e` | ✅ UNTOUCHED |
| **Stage 5B** | `data/features/risk_profiles_detail.json` | `84dfea0cb4327bb037e63211259b194382ecfe83d83b0020cda2f05e2e70d8c5` | ✅ UNTOUCHED |
| **Stage 5B** | `data/features/risk_profile_summary.json` | `1bf457954190d928d622135b9fc71173d5892c1d7e3269df6fea622d75612d14` | ✅ UNTOUCHED |

---

## 7. Stage 6 Sign-Off & Status

Stage 6 (Risk Intelligence API & Backend Service Layer) is **APPROVED and COMPLETE**.
- Zero modifications to prior stages.
- Zero mathematical recalculations in API endpoints.
- Read-only consumption verified through SHA-256 runtime checks.
- 100% test pass rate (171/171 tests).
