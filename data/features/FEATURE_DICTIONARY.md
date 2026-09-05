# MPLADS Master Work Table Feature Dictionary

**Document Version:** 1.0 (Phase 2 Data Foundation)  
**Governing Specifications:** `00_MASTER_PROJECT_CONTEXT.md`, `01_REAL_DATA_CONTRACT.md`, `02_INTELLIGENCE_ENGINE_SPEC.md`  
**Dataset Artifact:** `data/features/works_master.csv`  
**Total Canonical Records:** 26,081 (One row per canonical Work ID)  
**Total Columns:** 56  

---

## Provenance Classification

All features in this dataset fall into exactly two categories:
1. **`OFFICIAL_SOURCE`**: Data directly extracted and normalized from official public MPLADS/eSAKSHI CSV exports without modification of facts.
2. **`DERIVED_FEATURE`**: Mathematically, chronologically, or administratively computed features traceable directly to official source data.

> **Zero Synthetic Data Policy**: There are NO synthetic values, NO fabricated physical progress percentages, NO fraud probabilities, and NO supervised fraud labels in this dataset.

---

## 1. Primary Identification & Source Provenance

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `canonical_work_id` | String | `OFFICIAL_SOURCE` | All work CSVs | The unique, normalized primary key of the work (e.g. `WS/MP620/2024-2025/133166`). Extracted by stripping whitespace/tab artifacts and canonical regex matching. |
| `source_sanctioned` | Boolean | `DERIVED_FEATURE` | Works Sanctioned | `True` if this work appears in the official `Works Sanctioned.csv` export. |
| `source_expenditure` | Boolean | `DERIVED_FEATURE` | Expenditure | `True` if this work appears in the official `Expenditure on Completed and On-going Works as on Date.csv` export. |
| `source_completed` | Boolean | `DERIVED_FEATURE` | Works Completed | `True` if this work appears in the official `Works Completed.csv` export. |
| `source_count` | Integer | `DERIVED_FEATURE` | All work CSVs | Total number of distinct official sources containing records for this work (Range: 1 to 3). |
| `data_coverage_percentage` | Float | `DERIVED_FEATURE` | All work CSVs | Percentage metric (0.0% to 100.0%) measuring how much relevant administrative information is available across identification (15%), sanction amount (15%), dates (20%), expenditure (20%), completion (10%), and evidence (10%). Prevents missing information from being mistaken for low risk. |

---

## 2. Administrative & Geographic Attributes

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `work_category` | String | `OFFICIAL_SOURCE` | Sanctioned / Completed | Primary administrative category of work (e.g. `Normal/Others`, `Repair and Renovation`, `Trust and Society`, `Bar and Associations`). |
| `state` | String | `OFFICIAL_SOURCE` | Sanctioned / Completed / Expenditure | State or Union Territory where the work is sanctioned or executed. |
| `ida` | String | `OFFICIAL_SOURCE` | Sanctioned / Completed / Expenditure | Implementing District Authority name and designation (e.g. `DHARWAD(DEPUTY COMMISSIONER DHARWAR_IDA)`). |
| `mp_name` | String | `OFFICIAL_SOURCE` | Sanctioned / Completed / Expenditure | Name of the Member of Parliament recommending the work. |
| `constituency` | String | `OFFICIAL_SOURCE` | Sanctioned / Completed / Expenditure | Parliamentary constituency associated with the work. |
| `work_description` | String | `OFFICIAL_SOURCE` | Works Sanctioned | Textual description of work scope recorded during sanction stage. |
| `work_status` | String | `OFFICIAL_SOURCE` | Works Sanctioned | Official administrative status in the sanction module (e.g. `Physical Inspection`, `Vendor Identification`, `Sanction`, `Work partially Completed`, `Work Completed`, `Time Estimation`). |

---

## 3. Timeline & Milestone Features

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `recommended_date` | Date (ISO) | `OFFICIAL_SOURCE` | Works Sanctioned | Date when the work was recommended by the Hon'ble MP. Format: `YYYY-MM-DD`. |
| `sanction_date` | Date (ISO) | `OFFICIAL_SOURCE` | Works Sanctioned | Date when official administrative sanction was issued by the IDA. Format: `YYYY-MM-DD`. |
| `sanction_delay_days` | Integer | `DERIVED_FEATURE` | Works Sanctioned | Elapsed days between recommendation and sanction: `sanction_date - recommended_date`. Null if either date is missing. |
| `completion_date` | Date (ISO) | `OFFICIAL_SOURCE` | Works Completed | Date when completion was officially recorded. Format: `YYYY-MM-DD`. |
| `completion_duration_days` | Integer | `DERIVED_FEATURE` | Sanctioned & Completed | Elapsed days between sanction and completion: `completion_date - sanction_date`. Null if either date is missing. |
| `work_age_since_sanction_days` | Integer | `DERIVED_FEATURE` | Works Sanctioned | Elapsed days from `sanction_date` to platform reference date (`2026-09-04`). |
| `stale_sanction_inactivity_days` | Integer | `DERIVED_FEATURE` | All work CSVs | Operational monitoring metric for sanctioned works that have **neither expenditure records nor completion records**: `REFERENCE_DATE - sanction_date`. Null if active or completed. |

---

## 4. Financial & Disbursement Features

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `sanction_amount` | Float | `OFFICIAL_SOURCE` | Works Sanctioned | Officially sanctioned financial limit in Indian Rupees (₹). |
| `total_fund_disbursed` | Float | `DERIVED_FEATURE` | Expenditure | Aggregated cumulative funds disbursed for this work: `SUM(fund_disbursed_amount)`. Null if no expenditure records exist (never falsely zeroed). |
| `completed_amount` | Float | `OFFICIAL_SOURCE` | Works Completed | Total amount recorded as disbursed in `Works Completed.csv`. Null if completed record is absent or empty (never falsely zeroed). |
| `utilisation_percentage` | Float | `DERIVED_FEATURE` | Sanctioned & Expenditure | `(total_fund_disbursed / sanction_amount) * 100`. Only computed when both values are available and `sanction_amount > 0`. |
| `expenditure_to_sanction_ratio` | Float | `DERIVED_FEATURE` | Sanctioned & Expenditure | Ratio of expenditure to sanction: `total_fund_disbursed / sanction_amount`. |
| `completed_disbursement_difference` | Float | `DERIVED_FEATURE` | Sanctioned & Completed | Difference between completed disbursed amount and sanctioned amount: `completed_amount - sanction_amount`. |
| `completed_disbursement_ratio` | Float | `DERIVED_FEATURE` | Sanctioned & Completed | Percentage ratio: `(completed_amount / sanction_amount) * 100`. |

---

## 5. Expenditure Activity & Payment Aggregation

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `payment_record_count` | Integer | `DERIVED_FEATURE` | Expenditure | Total number of payment installment records for this work (0 if no expenditure records). |
| `successful_payment_count` | Integer | `DERIVED_FEATURE` | Expenditure | Number of installment records with `payment_status == 'Payment Success'`. |
| `in_progress_payment_count` | Integer | `DERIVED_FEATURE` | Expenditure | Number of installment records with `payment_status == 'Payment In-Progress'`. |
| `first_expenditure_date` | Date (ISO) | `DERIVED_FEATURE` | Expenditure | Earliest recorded payment date for this work. |
| `last_expenditure_date` | Date (ISO) | `DERIVED_FEATURE` | Expenditure | Most recent recorded payment date for this work. |

---

## 6. Vendor Relationship Features

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `unique_vendor_count` | Integer | `DERIVED_FEATURE` | Expenditure | Count of distinct vendor entities receiving payments for this work. |
| `vendor_names` | String | `OFFICIAL_SOURCE` | Expenditure | Semicolon-delimited list of distinct vendor names associated with this work. |
| `primary_vendor_name` | String | `DERIVED_FEATURE` | Expenditure | The single vendor entity receiving the largest aggregate disbursement for this work. |
| `vendor_work_count` | Integer | `DERIVED_FEATURE` | Expenditure | Total number of distinct works assigned to `primary_vendor_name` across the entire national dataset. (Neutral relationship indicator: "Repeated vendor engagement"). |
| `vendor_total_disbursed` | Float | `DERIVED_FEATURE` | Expenditure | Cumulative total funds disbursed to `primary_vendor_name` across all works in the dataset. |
| `vendor_work_count_same_constituency` | Integer | `DERIVED_FEATURE` | Expenditure | Total distinct works assigned to `primary_vendor_name` within the same parliamentary constituency. |
| `vendor_work_count_same_ida` | Integer | `DERIVED_FEATURE` | Expenditure | Total distinct works assigned to `primary_vendor_name` under the same IDA jurisdiction. |

---

## 7. Status Consistency & Evidence Features

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `status_completed_record_present` | Boolean | `DERIVED_FEATURE` | Works Completed | Boolean flag indicating whether an official completed work record exists. |
| `status_consistency_flag` | String | `DERIVED_FEATURE` | Sanctioned & Completed | Status alignment signal. Values: `CONSISTENT`, `COMPLIANCE_STATUS_DESYNCH` (completed in Completed file but still marked `Physical Inspection` in Sanctioned file), `SANCTIONED_PENDING_COMPLETION`, or `NOT_APPLICABLE`. |
| `completed_work_description` | String | `OFFICIAL_SOURCE` | Works Completed | Description of work as verified at the completion stage. |
| `evidence_image_available` | Boolean | `OFFICIAL_SOURCE` | Works Completed | `True` if `Image == 'Images'`, `False` if `Image == 'N/A'`. Null if work is not in `Works Completed.csv`. |
| `evidence_data_available` | Boolean | `DERIVED_FEATURE` | Works Completed | `True` if official public export provided an evidence availability indicator. (Explicitly badged: "Image availability indicator from official public export", NOT computer vision verified). |

---

## 8. Statistical Peer Benchmarking Features

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `peer_count` | Integer | `DERIVED_FEATURE` | Works Sanctioned | Number of works in the work's primary cohort `(State, Work Category)`. Only computed if $N \ge 5$. |
| `peer_q1` | Float | `DERIVED_FEATURE` | Works Sanctioned | 25th percentile sanction amount of the cohort in ₹. |
| `peer_median` | Float | `DERIVED_FEATURE` | Works Sanctioned | 50th percentile (median) sanction amount of the cohort in ₹. |
| `peer_q3` | Float | `DERIVED_FEATURE` | Works Sanctioned | 75th percentile sanction amount of the cohort in ₹. |
| `peer_iqr` | Float | `DERIVED_FEATURE` | Works Sanctioned | Interquartile range: `peer_q3 - peer_q1`. |
| `cost_deviation_percentage` | Float | `DERIVED_FEATURE` | Works Sanctioned | Percentage deviation from peer cohort median: `((sanction_amount - peer_median) / peer_median) * 100`. |
| `cost_deviation_status` | String | `DERIVED_FEATURE` | Works Sanctioned | Categorical benchmark position: `BELOW_PEER_RANGE` ($< Q1$), `WITHIN_PEER_RANGE` ($Q1 \le x \le Q3$), `ABOVE_PEER_RANGE` ($> Q3$), or `INSUFFICIENT_PEERS` ($N < 5$). |

---

## 9. MP Allocation & Calamity Context Features

| Feature Name | Type | Classification | Source Dataset(s) | Description / Derivation |
|---|---|---|---|---|
| `allocated_amount` | Float | `OFFICIAL_SOURCE` | Allocated Limit | Total statutory MPLADS allocation for the MP's constituency in ₹. |
| `allocation_match` | Boolean | `DERIVED_FEATURE` | Allocated Limit | `True` if the MP and constituency successfully joined to the allocation register. (100% match for all sanctioned works). |
| `calamity_consent_present` | Boolean | `DERIVED_FEATURE` | Calamity Consent | `True` if the MP has consented funds toward National or State calamities. Contextual indicator only. |
| `calamity_consent_count` | Integer | `DERIVED_FEATURE` | Calamity Consent | Total number of calamity contribution consents recorded for this MP. |
| `calamity_consent_amount` | Float | `DERIVED_FEATURE` | Calamity Consent | Total amount consented by the MP for calamity relief in ₹. |

---

## 10. ML Anomaly Features (Stage 4B — Isolation Forest)

**Output Artifacts:**
- `data/features/ml_anomaly_scores.csv` — Per-work anomaly scores for all scorable + not-scorable works
- `data/features/ml_anomaly_signals.csv` — MonitoringSignal records for works below signal emission threshold
- `data/features/ml_training_profile.json` — Summary statistics of the training run

**Model Artifacts:**
- `ml/artifacts/isolation_forest_sanctioned.joblib` — Cohort A (Sanctioned) model
- `ml/artifacts/isolation_forest_expenditure.joblib` — Cohort B (Expenditure) model
- `ml/artifacts/training_metadata.json` — Training configuration and parameters
- `ml/artifacts/feature_transforms.json` — Feature transformation documentation

> **IMPORTANT**: ML anomaly scores are statistical anomaly signals, NOT fraud probabilities.

### 10.1 Input Features — Cohort A (Sanctioned Works, N=21,955)

| Feature Name | Type | Transform | Source Column | Formula |
|---|---|---|---|---|
| `log_sanction_amount` | Float | `log1p` | `sanction_amount` | `numpy.log1p(sanction_amount)` |
| `sanction_delay_days` | Integer | None | `sanction_delay_days` | Raw value, no transform |
| `signed_log_cost_deviation_pct` | Float | `signed_log` | `cost_deviation_percentage` | `sign(cost_deviation_pct) * log1p(abs(cost_deviation_pct))` |

**Not Scorable**: 45 works with missing `cost_deviation_percentage` (INSUFFICIENT_PEERS, peer count < 5).

### 10.2 Input Features — Cohort B (Expenditure Works, N=4,719)

| Feature Name | Type | Transform | Source Column | Formula |
|---|---|---|---|---|
| `log_total_fund_disbursed` | Float | `log1p` | `total_fund_disbursed` | `numpy.log1p(total_fund_disbursed)` |
| `log_payment_record_count` | Float | `log1p` | `payment_record_count` | `numpy.log1p(payment_record_count)` |
| `log_vendor_work_count` | Float | `log1p` | `vendor_work_count` | `numpy.log1p(vendor_work_count)` |
| `last_expenditure_age_days` | Integer | `date_diff` | `last_expenditure_date` | `(REFERENCE_DATE - last_expenditure_date).days` |

### 10.3 Output Schema — `ml_anomaly_scores.csv`

| Column | Type | Description |
|---|---|---|
| `work_id` | String | Canonical work ID |
| `cohort` | String | `SANCTIONED` or `EXPENDITURE` |
| `anomaly_score` | Float (nullable) | Raw `decision_function()` output. More negative = more anomalous. |
| `model_anomaly_label` | Integer (nullable) | Native IF `predict()` output: -1 (anomaly) or 1 (normal) |
| `percentile_rank` | Float (nullable) | 0 = most anomalous, 100 = least anomalous within cohort |
| `ml_signal_emitted` | Boolean | `True` if `percentile_rank <= signal_threshold_percentile` (default: 10) |
| `model_version` | String | Model identifier (e.g., `isolation_forest_v1_sanctioned`) |
| `ml_score_status` | String | `SCORED` or `NOT_SCORABLE` |
| `ml_score_reason` | String (nullable) | Reason for `NOT_SCORABLE` status |
| `severity` | String (nullable) | `VERY_HIGH` (<=1%), `HIGH` (1-5%), `MEDIUM` (5-10%), or null |
| `feature_values` | JSON String | Transformed feature values used for scoring |
| `explanation` | String (nullable) | Descriptive, non-causal explanation (emitted signals only) |
| `source_fields` | String | List of original source columns |

### 10.4 Key Design Decisions

- **No StandardScaler**: Isolation Forest is scale-invariant; log/signed-log transforms suffice.
- **No Cohort C**: Explicitly excluded (small sample, feature overlap, double-counting risk).
- **`vendor_total_disbursed` excluded**: r=0.75 correlation with `vendor_work_count`.
- **`contamination="auto"`**: Makes no assumption about anomaly prevalence.
- **`signal_threshold_percentile=10`**: Platform emission threshold, not contamination parameter.
- **A∩B overlap (638 works)**: Both scores stored; treated as ONE ML evidence category (not independent evidence).

---

## 11. Stage 5B Risk Profiles (`risk_profiles.csv`)

Generated by `backend.services.run_evidence_fusion` implementing `data/methodology/STAGE_5A_EVIDENCE_FUSION_METHODOLOGY_v1.2.md`.
Provides deterministic intelligence prioritization metrics for human verification across all 26,081 canonical works.

### 11.1 Columns in `risk_profiles.csv`

| Column | Type | Description | Range / Values |
|---|---|---|---|
| `work_id` | String | Canonical work identifier | Primary key (26,081 unique works) |
| `overall_priority` | Float | Renormalized composite priority score | [0.0, 100.0] |
| `priority_band` | String | Intelligence review priority tier | `LOW` (0–29), `MODERATE` (30–49), `HIGH` (50–69), `SERIOUS` (70–100) |
| `evidence_strength` | String | Multi-signal independent convergence tier | `NONE` (0.0), `LIMITED` (0.5–1.99), `MODERATE` (2.0–2.99), `STRONG` (≥3.0) |
| `data_coverage_pct` | Float | 5-component transparency availability score | 20.0%, 40.0%, 60.0%, 80.0%, 100.0% |
| `financial_score` | Float (nullable) | Financial dimension risk score | [0.0, 100.0] or null if unassessed |
| `compliance_score` | Float (nullable) | Compliance dimension risk score | [0.0, 100.0] or null if unassessed |
| `operational_score` | Float (nullable) | Operational dimension risk score | [0.0, 100.0] or null if unassessed |
| `relationship_score` | Float (nullable) | Relationship dimension risk score | [0.0, 100.0] or null if unassessed |
| `evidence_score` | Float (nullable) | Evidence dimension risk score | [0.0, 100.0] (0.0 in prototype) or null |
| `recommended_action` | String | Human review recommendation | `Monitor`, `Request clarification`, `Targeted verification`, etc. |
| `active_family_count` | Integer | Count of active substantive families | 0 to 5 |
| `effective_independent_count` | Float | Dependency-adjusted independent support count | 0.0 to 5.0 |
| `total_signal_count` | Integer | Total fired signals for work | ≥ 0 |
| `ml_observation_present` | Boolean | Whether an ML statistical anomaly signal fired | `True` or `False` |

### 11.2 Supporting Output Files

- `data/features/risk_profiles_detail.json`: Full structured explanations per work, including PCD breakdowns, dependency graph connected components, anchors, multipliers, and feature context.
- `data/features/risk_profile_summary.json`: Aggregate distribution statistics, dimension summaries, and population reconciliation.


