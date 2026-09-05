# Stage 5A — Evidence Fusion & Risk Profile Methodology

**Document Type:** Methodology Design Only (No implementation)
**Reference Date:** 2026-09-04
**Total Universe:** 26,081 canonical works
**Governing Specifications:** `00_MASTER_PROJECT_CONTEXT.md`, `01_REAL_DATA_CONTRACT.md`, `02_INTELLIGENCE_ENGINE_SPEC.md`, `03_ARCHITECTURE_AND_BUILD_RULES.md`
**Prerequisite Stages:** Stage 3 (47,236 deterministic signals) + Stage 4B (2,668 ML signals)
**Revision:** 1.2 — Final consistency patch

---

### Change Log from v1.1

| # | Part | Issue | Correction |
|---|---|---|---|
| 1 | A | Pairwise dependency discount could allow ML evidence to count as multiple independent corroborators | Replaced with **global evidence-dependency graph/connected-component** method. Each component has one deterministic anchor. Non-anchors receive 0.50 multiplier globally. |
| 2 | B | Hard-coded image subgroup counts not independently verified; Sanc+Comp dimension count wrong | All counts re-derived from `works_master.csv`. All-Three image=True is **0** (not assumed). Sanc+Comp corrected to **4** available dimensions (weight 85), not 5 (100). |
| 3 | C | Invalid invariant T24: "Sanc-Only HIGH > All-Three MEDIUM" not generally valid | Removed. Replaced with mathematically valid renormalization invariants. |
| 4 | D | Evidence dimension renamed to "Documentation Completeness" in v1.1 | Restored frozen platform name **EVIDENCE**. Current prototype state documented. |
| 5 | E | ACTIVITY_STALL semantics unclear for Exp-Only works | Clarified observation-based language per subpopulation. |
| 6 | F | Recommended action matrix lacked guidance on evidence strength role | Added explicit guidance notes. |
| 7 | G | ML→Financial mapping not labelled as governance decision | Labelled as **GOVERNANCE/PLATFORM MAPPING** with feature-level justification. |
| 8 | I | Test suite not categorized; 36 tests | Reorganized into 4 categories (A–D) with **39** enforceable tests. |

### What Was Intentionally Preserved from v1.1

- 5 frozen risk dimensions and weights (25/20/20/15/20)
- Coverage-aware renormalization formula
- PCD weights [1.0, 0.30, 0.10]
- Reliability multipliers R1=1.0, R2=0.9, R3=0.8, R4=0.6
- Dependency multiplier = 0.50
- One ML platform family (`ML_ANOMALY`)
- Evidence strength concept (NONE/LIMITED/MODERATE/STRONG)
- Human-in-the-loop workflow and action categories
- Safety/terminology policy; no-guilt/no-accusation
- Stage 5A/5B boundary
- Stage 3 signal definitions (unchanged)
- Stage 4B model methodology (unchanged)

---

## 1. Purpose

Stage 5 is the **Evidence Fusion & Risk Prioritization Layer**. It is NOT another anomaly detector.

Its job is to combine existing Stage 3 deterministic signals and Stage 4B ML anomaly signals into a transparent, per-work **Risk Profile** that answers:

> **Which MPLADS work needs attention first, why, what evidence supports that concern, how strong is the evidence, how complete is the data, and what should an authorized officer do next?**

### 1.1 What Stage 5 IS

| It IS | Description |
|---|---|
| An evidence fusion engine | Combines heterogeneous signals into a unified profile |
| A prioritization layer | Ranks works by urgency of human attention |
| A transparency layer | Explains every score from contributing signals |
| A coverage reporter | Shows what data was available vs missing |
| A strength assessor | Evaluates how independent and reliable the evidence is |
| A triage recommender | Suggests proportionate next steps |

### 1.2 What Stage 5 is NOT

| It is NOT | Why |
|---|---|
| A fraud classifier | No labelled fraud data exists |
| A fraud probability | Must never output P(fraud) |
| A guilt determinator | Human officers make all determinations |
| An automated enforcement system | Human-in-the-loop is mandatory |
| A replacement for deterministic rules | Rules feed into fusion; fusion does not replace rules |
| A black-box model | Every coefficient and formula is documented |

---

## 2. Scope

### 2.1 In Scope (Stage 5A Methodology)

- Signal-to-dimension mapping for all 11 Stage 3 signal types + 1 ML signal type
- Evidence family definitions and dependency handling
- Signal reliability framework
- Global evidence-dependency graph / connected-component model
- Risk dimension scoring formulas (0–100)
- Dimension availability and family-level assessability
- Data coverage computation (verified arithmetic)
- Evidence strength classification
- Overall priority calculation with renormalization
- Priority bands and recommended actions
- Explanation schema
- Human-in-the-loop workflow
- False positive feedback schema
- 20 edge case definitions
- 39 validation test specifications

### 2.2 Out of Scope (Deferred)

- Predictive risk models — FUTURE extension
- Graph/relationship intelligence beyond `REPEATED_VENDOR_ENGAGEMENT` — FUTURE
- Citizen verification — FUTURE/OPTIONAL
- Duplicate image / stage consistency analysis — FUTURE
- Physical progress percentage — NOT available
- PAN/bank/GPS data — NOT available, NOT pursued

---

## 3. Frozen Inputs

### 3.1 Stage 3: Deterministic Monitoring Signals

**Source:** `data/features/monitoring_signals.csv`
**Total rows:** 47,236
**Total unique works with deterministic signals:** 26,063

| Signal Type | Category | Count | Severity Distribution |
|---|---|---:|---|
| `SANCTIONED_WITHOUT_ACTIVITY` | OPERATIONAL | 17,935 | HIGH: 16,405 / MEDIUM: 1,530 |
| `SANCTION_DELAY_OBSERVATION` | TIMELINE | 10,897 | MEDIUM: 6,392 / HIGH: 3,444 / VERY_HIGH: 1,061 |
| `PEER_COST_DEVIATION` | PEER_COST | 7,567 | VERY_HIGH: 4,015 / HIGH: 2,069 / MEDIUM: 1,483 |
| `EXPENDITURE_WITHOUT_COMPLETION` | OPERATIONAL | 4,716 | LOW: 4,716 |
| `STATUS_SYNC_OBSERVATION` | STATUS_SYNC | 2,675 | MEDIUM: 2,675 |
| `REPEATED_VENDOR_ENGAGEMENT` | RELATIONSHIP | 1,775 | HIGH: 1,497 / MEDIUM: 278 |
| `EVIDENCE_IMAGE_UNAVAILABLE` | EVIDENCE | 1,233 | LOW: 1,233 |
| `HIGH_UTILISATION` | FINANCIAL | 292 | MEDIUM: 292 |
| `MISSING_DESCRIPTION` | DATA_QUALITY | 53 | LOW: 53 |
| `COMPLETION_AMOUNT_MISMATCH` | FINANCIAL | 52 | MEDIUM: 41 / HIGH: 11 |
| `SAME_DAY_SANCTION_OBSERVATION` | TIMELINE | 41 | INFO: 41 |

### 3.2 Stage 4B: ML Anomaly Signals

**Source:** `data/features/ml_anomaly_signals.csv` + `data/features/ml_anomaly_scores.csv`
**Signal type:** `ML_ANOMALY_SCORE` | **Category:** `ML_UNSUPERVISED`
**Total emitted ML signals:** 2,668 (Cohort A: 2,196 + Cohort B: 472)
**Unique works with emitted ML signals:** 2,647
**Works emitted in BOTH cohorts:** 21
**NOT_SCORABLE in Cohort A:** 45 | **NOT_SCORABLE in Cohort B:** 0

**Cohort A features:** `log1p(sanction_amount)`, `sanction_delay_days`, `signed_log(cost_deviation_percentage)`
**Cohort B features:** `log1p(total_fund_disbursed)`, `log1p(payment_record_count)`, `log1p(vendor_work_count)`, `last_expenditure_age_days`

### 3.3 Works Master — Source Subpopulations

**Source:** `data/features/works_master.csv` | **Total:** 26,081

The 26,081 works partition into exactly 5 non-empty, mutually exclusive subpopulations. All other Boolean combinations have zero members (verified).

| Subpopulation | Boolean Condition | Count |
|---|---|---:|
| Sanc-Only | `S=T, E=F, C=F` | 18,365 |
| Exp-Only | `S=F, E=T, C=F` | 4,081 |
| Sanc+Comp | `S=T, E=F, C=T` | 2,997 |
| Sanc+Exp | `S=T, E=T, C=F` | 635 |
| All-Three | `S=T, E=T, C=T` | 3 |
| **Sum** | | **26,081** ✓ |

**Source totals (non-exclusive):**

| Flag | Count | Derivation |
|---|---:|---|
| `source_sanctioned = True` | 22,000 | 18,365 + 2,997 + 635 + 3 |
| `source_expenditure = True` | 4,719 | 4,081 + 635 + 3 |
| `source_completed = True` | 3,000 | 2,997 + 3 |
| S ∩ E | 638 | 635 + 3 |
| S ∩ C | 3,000 | 2,997 + 3 |
| E ∩ C | 3 | 3 |

### 3.4 Image Availability (Completed Records Only)

`evidence_image_available` is defined only for completed records. **OBSERVED from `works_master.csv`:**

| Completed Subpopulation | Count | image=True | image=False |
|---|---:|---:|---:|
| Sanc+Comp | 2,997 | 1,767 | 1,230 |
| All-Three | 3 | **0** | **3** |
| **Total completed** | **3,000** | **1,767** | **1,233** |

### 3.5 Signal Coverage

| Metric | Count |
|---|---:|
| Works with ≥1 deterministic signal | 26,063 |
| Works with ≥1 ML emitted signal | 2,647 |
| Works with ≥1 combined signal | 26,064 |
| Works with zero deterministic signals | 18 (all Sanc+Comp) |
| Works with zero combined signals | 17 (all Sanc+Comp) |

---

## 4. Design Principles

1. **Deterministic & Reproducible:** Same inputs → same outputs.
2. **No Black Box:** Every coefficient, threshold, formula is documented.
3. **Alert-Count Resistant:** Correlated signals must not overwhelm independent signals.
4. **Missing Data ≠ Low Risk:** Missing data reduces coverage; unavailable dimensions excluded from denominator.
5. **Missing Data ≠ Evidence of a Problem:** Documentation gaps affect coverage only, never substantive risk or evidence strength.
6. **ML Is ONE Evidence Family:** A+B cohorts → one family. max(A, B) used.
7. **Global Dependency Accounting:** ML evidence cannot count as multiple independent corroborators.
8. **No Fraud Language:** Anomalies and deviations. Humans determine intent.
9. **Proportionate Action:** Priority band + evidence strength + coverage → recommended action.
10. **Explainable:** Every score traceable to specific observed values.
11. **Configurable:** All parameters in one configuration section.
12. **Efficient Human Attention:** Minimize inflation; avoid unsupported conclusions.

---

## 5. Signal Taxonomy

### 5.1 Four Semantic Categories

| Category | Description | → Dimension Score | → Evidence Strength |
|---|---|:---:|:---:|
| **Substantive** | Observable deviation or anomaly | Yes | Yes |
| **Informational** | Administrative observation, minimal risk | Minimal (INFO=10) | No |
| **Data-Gap** | Missing documentation/evidence | No (coverage only) | No |
| **ML-Statistical** | Statistical unusualness, unsupervised | Yes (with dependency handling) | Yes (with dependency handling) |

### 5.2 Signal Classification and Dimension Mapping

| Signal Type | Category | Primary Dimension | Evidence Family |
|---|---|---|---|
| `SANCTIONED_WITHOUT_ACTIVITY` | Substantive | Operational (20%) | `ACTIVITY_STALL` |
| `SANCTION_DELAY_OBSERVATION` | Substantive | Compliance (20%) | `TIMELINE_COMPLIANCE` |
| `PEER_COST_DEVIATION` | Substantive | Financial (25%) | `FINANCIAL_BENCHMARK` |
| `EXPENDITURE_WITHOUT_COMPLETION` | Substantive | Operational (20%) | `ACTIVITY_STALL` |
| `STATUS_SYNC_OBSERVATION` | Substantive | Compliance (20%) | `STATUS_CONSISTENCY` |
| `REPEATED_VENDOR_ENGAGEMENT` | Substantive | Relationship (15%) | `VENDOR_CONCENTRATION` |
| `HIGH_UTILISATION` | Substantive | Financial (25%) | `FINANCIAL_UTILISATION` |
| `COMPLETION_AMOUNT_MISMATCH` | Substantive | Financial (25%) | `FINANCIAL_MISMATCH` |
| `EVIDENCE_IMAGE_UNAVAILABLE` | Data-Gap | Evidence (20%) | `DOC_COMPLETENESS` |
| `MISSING_DESCRIPTION` | Data-Gap | Evidence (20%) | `DOC_COMPLETENESS` |
| `SAME_DAY_SANCTION_OBSERVATION` | Informational | Compliance (20%) | `TIMELINE_COMPLIANCE` |
| `ML_ANOMALY_SCORE` | ML-Statistical | Financial (25%) | `ML_ANOMALY` |

### 5.3 ACTIVITY_STALL Semantics by Subpopulation (Part E)

**`SANCTIONED_WITHOUT_ACTIVITY`:**
- For **Sanc-Only**: "This work has a sanction record but no expenditure or completion activity is observed in the supplied data export."
- For **Sanc+Comp**: "Sanction and completion records exist but no expenditure activity is observed."
- Does NOT fire for **Exp-Only** (no sanction record).

**`EXPENDITURE_WITHOUT_COMPLETION`:**
- For **Exp-Only**: "Expenditure records exist but no completion record appears in the supplied data export." NOT "stalled after sanction" — there is no sanction record.
- For **Sanc+Exp**: "Both sanction and expenditure exist but no completion record appears."

**Language rule:** Use data-observation language ("not observed in supplied export"), not causal language ("stalled after sanction") when the causal prerequisite is absent.

### 5.4 Evidence Dimension — Frozen Platform Name, Current Prototype State (Part D)

**EVIDENCE** is a frozen platform risk dimension as defined in `02_INTELLIGENCE_ENGINE_SPEC.md` §4. In the current prototype, available evidence-related data are limited to documentary completeness metadata (image availability, description completeness). These data-gap indicators affect Data Coverage but do not constitute substantive negative Evidence risk. Actual substantive evidence analysis is deferred until image/document content is available.

**Current prototype:**
- Evidence risk score = 0 for all works (no substantive evidence signals exist).
- Data-Gap signals reduce Data Coverage.
- Data-Gap signals do NOT increase Evidence Strength.

**Evidence dimension score rule:**

```
evidence_dimension_score = min(100, Σ family_score_j)
    for each family j mapped to Evidence
    WHERE family j contains ≥1 fired SUBSTANTIVE signal

# Current prototype: DOC_COMPLETENESS has only Data-Gap signals.
# → evidence_dimension_score = 0 for all works.
```

**Invariants:**
- `EVIDENCE_IMAGE_UNAVAILABLE` MUST NOT increase substantive Evidence risk.
- `MISSING_DESCRIPTION` MUST NOT increase substantive Evidence risk.
- Adding a Data-Gap signal alone CANNOT increase Evidence Strength.

---

## 6. Evidence Families

### 6.1 Evidence Family Registry

| Family ID | Members | Dimension | Category |
|---|---|---|---|
| `TIMELINE_COMPLIANCE` | `SANCTION_DELAY_OBSERVATION`, `SAME_DAY_SANCTION_OBSERVATION` | Compliance | Substantive + Informational |
| `STATUS_CONSISTENCY` | `STATUS_SYNC_OBSERVATION` | Compliance | Substantive |
| `FINANCIAL_BENCHMARK` | `PEER_COST_DEVIATION` | Financial | Substantive |
| `FINANCIAL_UTILISATION` | `HIGH_UTILISATION` | Financial | Substantive |
| `FINANCIAL_MISMATCH` | `COMPLETION_AMOUNT_MISMATCH` | Financial | Substantive |
| `ML_ANOMALY` | `ML_ANOMALY_SCORE` (all cohorts) | Financial | ML-Statistical |
| `ACTIVITY_STALL` | `SANCTIONED_WITHOUT_ACTIVITY`, `EXPENDITURE_WITHOUT_COMPLETION` | Operational | Substantive |
| `VENDOR_CONCENTRATION` | `REPEATED_VENDOR_ENGAGEMENT` | Relationship | Substantive |
| `DOC_COMPLETENESS` | `EVIDENCE_IMAGE_UNAVAILABLE`, `MISSING_DESCRIPTION` | Evidence | Data-Gap |

### 6.2 Family Participation Rules

| Family | → Dimension Score | → Evidence Strength | → Data Coverage |
|---|:---:|:---:|:---:|
| All families except `DOC_COMPLETENESS` | Yes | Yes (with dependency handling) | No |
| `DOC_COMPLETENESS` | **No** | **No** | **Yes** |

---

## 7. Reliability Model

| Signal Type | Tier | Multiplier |
|---|---|---:|
| `SANCTION_DELAY_OBSERVATION` | R1 | 1.0 |
| `SAME_DAY_SANCTION_OBSERVATION` | R1 | 1.0 |
| `EVIDENCE_IMAGE_UNAVAILABLE` | R1 | 1.0 |
| `MISSING_DESCRIPTION` | R1 | 1.0 |
| `COMPLETION_AMOUNT_MISMATCH` | R1 | 1.0 |
| `SANCTIONED_WITHOUT_ACTIVITY` | R2 | 0.9 |
| `EXPENDITURE_WITHOUT_COMPLETION` | R2 | 0.9 |
| `STATUS_SYNC_OBSERVATION` | R2 | 0.9 |
| `REPEATED_VENDOR_ENGAGEMENT` | R2 | 0.9 |
| `HIGH_UTILISATION` | R2 | 0.9 |
| `PEER_COST_DEVIATION` | R3 | 0.8 |
| `ML_ANOMALY_SCORE` | R4 | 0.6 |

R1=1.0 (Directly Observed), R2=0.9 (Derived Deterministic), R3=0.8 (Statistical Benchmark), R4=0.6 (ML Unsupervised). All PROVISIONAL.

---

## 8. Global Evidence-Dependency Graph (Authoritative Connected-Component Logic)

### 8.1 Why a Global Model Is Required

Previous pairwise dependency models evaluated relationships pair-by-pair. If `ML_ANOMALY` shared dependency links with `TIMELINE_COMPLIANCE`, `FINANCIAL_BENCHMARK`, and `VENDOR_CONCENTRATION`, and all four were active simultaneously, pair-by-pair evaluation could allow the same ML evidence to serve as a separate corroborator across multiple independent components. The ML signal is ONE statistical observation; it cannot independently corroborate three separate families.

Under the authoritative **Global Evidence-Dependency Graph**, pairwise evaluation is strictly prohibited. All dependencies are resolved globally via connected components.

### 8.2 Declared Corroborating / Dependency Edges

The platform declares the following undirected dependency edges between evidence families based on shared underlying data fields:

| Family Edge (Undirected) | Justification |
|---|---|
| `ML_ANOMALY` — `TIMELINE_COMPLIANCE` | Cohort A uses `sanction_delay_days`. `SANCTION_DELAY_OBSERVATION` derives from the same field. |
| `ML_ANOMALY` — `FINANCIAL_BENCHMARK` | Cohort A uses `signed_log(cost_deviation_percentage)`. `PEER_COST_DEVIATION` derives from the same field. |
| `ML_ANOMALY` — `VENDOR_CONCENTRATION` | Cohort B uses `log1p(vendor_work_count)`. `REPEATED_VENDOR_ENGAGEMENT` derives from the same field. |
| `STATUS_CONSISTENCY` — `ACTIVITY_STALL` | Both reflect lifecycle state. Status desynchronization often co-occurs with activity absence. |

All other cross-family pairs have **no edge** in the graph and are strictly **Independent (I)** unless they are within-family dependencies handled by PCD.

Specifically, the relationship between:
$$\text{FINANCIAL\_BENCHMARK} \longleftrightarrow \text{FINANCIAL\_UTILISATION}$$
is authoritatively resolved as **INDEPENDENT (I)**:
- `FINANCIAL_BENCHMARK` measures sanction amount relative to peer cost benchmarks.
- `FINANCIAL_UTILISATION` measures fund disbursement/utilisation ratio.
- They measure different underlying quantities and represent distinct phenomena.
- No dependency discount or edge connects them in this platform prototype.

### 8.3 Authoritative Connected-Component Algorithm

```
Step 1: Graph Construction (Nodes and Edges)
- Nodes = Active evidence families (families with ≥1 fired signal with severity > INFO, excluding DOC_COMPLETENESS).
- Edges = For each declared dependency edge where BOTH families are currently active, add an undirected edge (f_i, f_j).

Step 2: Connected Component Partitioning
- Partition graph G into mutually exclusive connected components {C_1, C_2, ..., C_k} using BFS/DFS or Union-Find.
- Every active family belongs to exactly ONE connected component.

Step 3: Deterministic Anchor Selection
Each connected component C_i must have exactly ONE deterministic anchor family a_i ∈ C_i.
Candidate families within C_i are sorted deterministically:
  1. family_score (descending)
  2. Max severity_score among fired signals in family (descending)
  3. Max reliability_multiplier among fired signals in family (descending)
  4. Fixed family registry order (ascending):
     TIMELINE_COMPLIANCE=1, STATUS_CONSISTENCY=2, FINANCIAL_BENCHMARK=3, 
     FINANCIAL_UTILISATION=4, FINANCIAL_MISMATCH=5, ML_ANOMALY=6, 
     ACTIVITY_STALL=7, VENDOR_CONCENTRATION=8

The first family in this deterministic sort order is selected as the component's sole anchor a_i.

Step 4: Global Multiplier Assignment
- Anchor family a_i: multiplier = 1.00.
- Non-anchor families (all other families f ∈ C_i \ {a_i}): multiplier = 0.50.
- Independent components (|C_i| = 1): the lone family is its own anchor and receives multiplier = 1.00.

Step 5: Application to Evidence Strength and Risk Scores
- Evidence Strength:
  effective_independent_count = ∑_{i=1}^k [ 1.00 + ∑_{f ∈ C_i \ {a_i}} 0.50 ]
- Dimension Risk Scores:
  - Same-dimension non-anchor: family_score × 0.50 contribution to dimension score.
  - Cross-dimension non-anchor: family_score × 1.00 contribution to its own dimension score (avoids cross-dimensional score suppression).
```

### 8.4 Worked 4-Node Test: ML + Timeline + Financial Benchmark + Vendor Concentration

**Active families:**
- `TIMELINE_COMPLIANCE` (score=70.0, dim=Compliance, registry=1)
- `FINANCIAL_BENCHMARK` (score=80.0, dim=Financial, registry=3)
- `VENDOR_CONCENTRATION` (score=60.0, dim=Relationship, registry=8)
- `ML_ANOMALY` (score=54.0, dim=Financial, registry=6)

**Graph Structure:**
- Edges: (ML, TIMELINE), (ML, BENCHMARK), (ML, VENDOR).
- All four families form **one single connected component**: $C = \{\text{TIMELINE}, \text{BENCHMARK}, \text{VENDOR}, \text{ML}\}$.

**Anchor Selection:**
- Candidate scores: BENCHMARK (80.0), TIMELINE (70.0), VENDOR (60.0), ML (54.0).
- Exactly ONE anchor: `FINANCIAL_BENCHMARK` (highest score 80.0).

**Multiplier Assignment & Evidence Count:**
| Family | Role | Evidence Multiplier | Contribution |
|---|---|---:|---:|
| `FINANCIAL_BENCHMARK` | Anchor | 1.00 | +1.00 |
| `TIMELINE_COMPLIANCE` | Non-anchor | 0.50 | +0.50 |
| `VENDOR_CONCENTRATION` | Non-anchor | 0.50 | +0.50 |
| `ML_ANOMALY` | Non-anchor | 0.50 | +0.50 |

$$\text{effective\_independent\_count} = 1.00 + 0.50 + 0.50 + 0.50 = 2.50 \implies \text{MODERATE}$$

**Strict Prohibition:**
Pairwise evaluation that treats ML as corroborating Timeline, Benchmark, and Vendor separately to produce a higher count (e.g., $4.0$ or $1.0 + 3 \times 1.0$) is strictly prohibited. The global component guarantees exactly ONE anchor ($1.00$) and bounds the result to $2.50$.

### 8.5 Worked Example: Two Independent Components

Active families:
- `FINANCIAL_BENCHMARK` (score=72.0, dim=Financial)
- `ML_ANOMALY` (score=54.0, dim=Financial)
- `ACTIVITY_STALL` (score=63.0, dim=Operational)

**Graph Structure:**
- Edge: (ML, BENCHMARK). No edge connects to ACTIVITY_STALL.
- Component 1: {BENCHMARK, ML} → Anchor = BENCHMARK (72.0 > 54.0). Multipliers: BENCHMARK=1.00, ML=0.50.
- Component 2: {ACTIVITY_STALL} → Independent component. Multiplier: ACTIVITY_STALL=1.00.

$$\text{effective\_independent\_count} = (1.00 + 0.50) + 1.00 = 2.50 \implies \text{MODERATE}$$

### 8.6 Invariant Properties of the Global Component Model

1. **Exactly One Anchor per Component:** Each connected component has exactly ONE anchor family contributing 1.00.
2. **Network-Wide Double-Counting Prevention:** ML (or any hub node) cannot independently corroborate multiple families. All connected nodes merge into one component with one anchor.
3. **No Multiple Credits across Connections:** A family connected to $k \ge 2$ families within the same component belongs to that component once and contributes once (1.00 if anchor, 0.50 if non-anchor).
4. **Adding a Dependent Cannot Increase Anchor Count:** Adding another active family with a dependency edge into an existing component merges into that component; the number of independent anchors remains strictly 1.
5. **Deterministic Tie-Breaking:** If two families in a component tie on score, severity, and reliability, the tie is broken deterministically by fixed registry order.
6. **Independent Components Preserved:** Active families without dependency edges remain in isolated components ($|C|=1$) and contribute 1.00.
7. **Pairwise Evaluation Eliminated:** There is zero pair-by-pair accumulation of evidence strength.

---

## 9. PCD Aggregation (Intra-Family)

### 9.1 Severity-to-Score Conversion

| Severity | Score |
|---|---:|
| `VERY_HIGH` | 90 |
| `HIGH` | 70 |
| `MEDIUM` | 45 |
| `LOW` | 25 |
| `INFO` | 10 |

PROVISIONAL.

### 9.2 ML Severity Score

```
ml_severity_score = (1 - percentile_rank / 100) × 90
```

For A+B overlap: `ml_severity = max(A_severity, B_severity)`. Second cohort is context only.

### 9.3 Deterministic Ordering Within a Family

Sort descending by:
1. Effective signal strength = `severity_score × reliability` (desc)
2. Severity score (desc)
3. Reliability (desc)
4. Signal registry order (asc): SDO=1, SDSO=2, SSO=3, PCD=4, HU=5, CAM=6, ML=7, SWA=8, EWC=9, RVE=10, EIU=11, MD=12

### 9.4 PCD Weights

Position 1 = 1.00, Position 2 = 0.30, Position 3+ = 0.10 each.

### 9.5 Family Score

```
family_score = min(100, Σ severity_i × pcd_weight_i × reliability_i)
```

---

## 10. Risk Dimension Scoring

### 10.1 Weights (Frozen): Financial=25, Compliance=20, Operational=20, Relationship=15, Evidence=20. Sum=100.

### 10.2 Dimension Score

```
dimension_score = min(100, Σ effective_family_contribution_j)
    for each family j mapped to this dimension
    WHERE family j has ≥1 fired SUBSTANTIVE or ML-STATISTICAL signal

effective_family_contribution_j =
    family_score_j × 1.00   if anchor OR in different dimension from anchor
    family_score_j × 0.50   if non-anchor AND in same dimension as anchor
```

### 10.3 Dimension Score States

- **Numeric (0–100):** Assessed. 0 = assessed, no deviations.
- **null:** Cannot assess. Excluded from priority.

`score=0` ≠ `score=null`. Officers must see the distinction.

---

## 11. Dimension Availability

### 11.1 Family Assessability

| Family | Assessable When |
|---|---|
| `TIMELINE_COMPLIANCE` | `source_sanctioned == True` |
| `STATUS_CONSISTENCY` | `source_sanctioned == True AND source_completed == True` |
| `FINANCIAL_BENCHMARK` | `source_sanctioned == True AND peer_count > 0` |
| `FINANCIAL_UTILISATION` | `source_sanctioned == True AND source_expenditure == True` |
| `FINANCIAL_MISMATCH` | `source_sanctioned == True AND source_completed == True` |
| `ML_ANOMALY` | ML score status = `SCORED` for ≥1 applicable cohort |
| `ACTIVITY_STALL` | Always |
| `VENDOR_CONCENTRATION` | `source_expenditure == True` |
| `DOC_COMPLETENESS` | `source_completed == True` |

### 11.2 Dimension Availability: available if ≥1 mapped family is assessable.

### 11.3 Dimension Availability by Subpopulation (Verified)

| Subpopulation | Financial | Compliance | Operational | Relationship | Evidence | Dims | Weight |
|---|:---:|:---:|:---:|:---:|:---:|---:|---:|
| **Sanc-Only** (18,365) | ✅ | ✅ | ✅ | ❌ | ❌ | 3 | 65 |
| **Exp-Only** (4,081) | ✅ (ML-B) | ❌ | ✅ | ✅ | ❌ | 3 | 60 |
| **Sanc+Comp** (2,997) | ✅ | ✅ | ✅ | ❌ | ✅ | 4 | 85 |
| **Sanc+Exp** (635) | ✅ | ✅ | ✅ | ✅ | ❌ | 4 | 80 |
| **All-Three** (3) | ✅ | ✅ | ✅ | ✅ | ✅ | 5 | 100 |

> [!IMPORTANT]
> **v1.2 CORRECTION:** Sanc+Comp works have `source_expenditure=False`, so Relationship (`VENDOR_CONCENTRATION`) is NOT available. Sanc+Comp has **4** available dimensions (weight sum 85), not 5 (100) as incorrectly stated in v1.1.

### 11.4 ML → Financial: Governance/Platform Mapping (Part G)

The mapping of `ML_ANOMALY_SCORE` to the Financial dimension is a **GOVERNANCE / PLATFORM MAPPING** decision.

**Cohort A** uses `log1p(sanction_amount)`, `sanction_delay_days`, `signed_log(cost_deviation_percentage)` — a mix of financial and compliance features. Not purely financial.

**Cohort B** uses `log1p(total_fund_disbursed)`, `log1p(payment_record_count)`, `log1p(vendor_work_count)`, `last_expenditure_age_days` — a mix of financial, operational, and relationship features. Not purely financial.

The ML signal is a **mixed anomaly signal**. It is mapped to Financial as a governance simplification because:
1. The spec positions ML within "Financial & Operational Intelligence."
2. Financial irregularity detection is the primary concern.
3. Single-dimension mapping avoids fragmenting one observation.

This does NOT mean "ML proves financial irregularity." ML is a statistical observation, not a determination of cause or intent.

---

## 12. Data Coverage

### 12.1 Purpose

Data Coverage = "How much source information was available?" It is a **transparency indicator**, NOT a risk factor.

**Coverage does NOT affect risk scores. Coverage does NOT increase risk scores.**

### 12.2 Components (5 binary, each 20%)

| Component | Available When |
|---|---|
| Sanction Data | `source_sanctioned == True` |
| Expenditure Data | `source_expenditure == True` |
| Completion Data | `source_completed == True` |
| Vendor Data | `source_expenditure == True` |
| Evidence Data | `source_completed == True AND evidence_image_available == True` |

```
data_coverage_pct = Σ (component_i × 20)
```

### 12.3 Coverage by Subpopulation (Verified Arithmetic)

Every count is derived from explicit Boolean conditions over `works_master.csv`. Partition sums to 26,081 (verified).

| Subpopulation | Count | S | E | C | V | Ev | Coverage |
|---|---:|:---:|:---:|:---:|:---:|:---:|---:|
| Sanc-Only | 18,365 | ✅ | ❌ | ❌ | ❌ | ❌ | 20% |
| Exp-Only | 4,081 | ❌ | ✅ | ❌ | ✅ | ❌ | 40% |
| Sanc+Comp (img=T) | 1,767 | ✅ | ❌ | ✅ | ❌ | ✅ | 60% |
| Sanc+Comp (img=F) | 1,230 | ✅ | ❌ | ✅ | ❌ | ❌ | 40% |
| Sanc+Exp | 635 | ✅ | ✅ | ❌ | ✅ | ❌ | 60% |
| All-Three (img=F) | 3 | ✅ | ✅ | ✅ | ✅ | ❌ | 80% |
| **Sum** | **26,081** | | | | | | |

> [!IMPORTANT]
> All 3 All-Three works have `evidence_image_available=False`. There are **zero** works with 100% coverage in the current dataset.
>
> Sanc+Comp partition: 1,767 (img=T) + 1,230 (img=F) = 2,997 ✓.
> Image=True is entirely within Sanc+Comp. All-Three contributes 0 image-available works.

---

## 13. Evidence Strength

### 13.1 Active Substantive Families

An evidence family is active if:
1. ≥1 fired signal has severity > INFO.
2. The family is NOT `DOC_COMPLETENESS` (Data-Gap signals do not form active nodes).
3. The family contains Substantive or ML-Statistical signals.

### 13.2 Effective Independent Count (Authoritative Connected-Component Algorithm)

The effective independent count is derived strictly from the global connected components of the evidence-dependency graph, NOT from pairwise discounts or pair-by-pair iterations:

```python
def compute_effective_independent_count(active_families, graph_edges):
    """
    Authoritative Global Connected-Component Algorithm.
    Zero pairwise counting. Zero pair-by-pair discounting.
    """
    # Step 1: Find connected components
    components = find_connected_components(nodes=active_families, edges=graph_edges)
    
    total_effective_count = 0.0
    
    for comp in components:
        # Step 2: Exactly one deterministic anchor per component
        anchor = select_deterministic_anchor(comp)
        
        for family in comp:
            if family == anchor:
                # Anchor contributes 1.00
                total_effective_count += 1.00
            else:
                # Non-anchor in the same component contributes 0.50
                total_effective_count += 0.50
                
    # Rule: A family belongs to exactly one component and contributes exactly once.
    return total_effective_count
```

### 13.3 Classification (Frozen Thresholds)

| Effective Count | Strength Band |
|---|---|
| 0 | `NONE` |
| 0.5 ≤ c < 2.0 | `LIMITED` |
| 2.0 ≤ c < 3.0 | `MODERATE` |
| c ≥ 3.0 | `STRONG` |

### 13.4 Semantics

| Level | Meaning | Does NOT Mean |
|---|---|---|
| `NONE` | No substantive signals fired | "Confirmed safe" |
| `LIMITED` | Single perspective or dependent perspectives | "Probably fine" |
| `MODERATE` | Two+ independent perspectives | "Suspicious / Guilty" |
| `STRONG` | Three+ converging independent perspectives | "Confirmed fraud" |

---

## 14. Overall Priority

### 14.1 Formula

```
overall_priority = Σ (dim_score_d × weight_d) / available_weight_sum
available_weight_sum = Σ weight_d  for available dimensions
```

### 14.2 Rules

1. Unavailable (null) dimensions: excluded from both numerator and denominator.
2. Available dimensions with score=0: contribute 0 to numerator; weight in denominator.
3. Result ∈ [0, 100].
4. If no available dimensions: `priority = null`, band = `INSUFFICIENT_DATA`.

### 14.3 Worked Examples

**Sanc-Only** (weight sum=65): fin=72, comp=63, ops=0 → (72×25+63×20+0×20)/65 = 3060/65 = **47.1** → MODERATE

**Exp-Only** (weight sum=60): fin=54, ops=25, rel=63 → (54×25+25×20+63×15)/60 = 2795/60 = **46.6** → MODERATE

**Sanc+Comp** (weight sum=85): fin=80, comp=70, ops=63, evi=0 → (80×25+70×20+63×20+0×20)/85 = 4660/85 = **54.8** → HIGH

### 14.4 Self-Audit: ML Alone Cannot Create SERIOUS

Sanc-Only with max ML only (percentile 0.0): ml_severity=90, ML family_score=90×1.0×0.6=54.0.
Financial=54.0. Compliance=0. Operational=0. Priority = 54×25/65 = 1350/65 = **20.8** → LOW ✓

---

## 15. Priority Bands (Frozen)

| Band | Range | Colour |
|---|---|---|
| LOW | 0–29 | Green |
| MODERATE | 30–49 | Yellow |
| HIGH | 50–69 | Orange |
| SERIOUS | 70–100 | Red |

From `02_INTELLIGENCE_ENGINE_SPEC.md` §6. Configurable.

---

## 16. Recommended Actions (Part F)

### 16.1 Action Matrix

| Priority | Evidence Strength | Coverage | Action |
|---|---|---|---|
| LOW | Any | Any | **Monitor** |
| MODERATE | LIMITED | Any | **Request clarification** |
| MODERATE | MODERATE+ | Any | **Request clarification** (with signal details) |
| HIGH | LIMITED | Any | **Targeted verification** |
| HIGH | MODERATE | ≥ 40% | **Prioritize field verification** |
| HIGH | STRONG | ≥ 40% | **Prioritize field verification** (expedited) |
| HIGH | Any | < 40% | **Data completion + targeted verification** |
| SERIOUS | LIMITED | Any | **Targeted verification** |
| SERIOUS | MODERATE | ≥ 40% | **Prioritize field verification** |
| SERIOUS | STRONG | ≥ 40% | **Escalate for audit** |
| SERIOUS | Any | < 40% | **Data completion + targeted verification** |

### 16.2 Guidance Notes (Part F Clarification)

- **Evidence Strength is critical for HIGH/SERIOUS escalation.** HIGH or SERIOUS priority with LIMITED evidence strength does NOT receive full escalation ("Escalate for audit"). The system requires convergent independent evidence before recommending formal audit referral.
- **MODERATE priority** generally maps to "Request clarification" regardless of evidence strength. This is proportionate: MODERATE-band works warrant information-gathering, not field action.
- **LOW priority** always maps to "Monitor." No immediate action required.
- **SERIOUS + STRONG + adequate coverage** is the ONLY combination that maps to "Escalate for audit."
- The system is NEVER autonomous in deciding guilt or initiating punitive action. Every recommended action is a suggestion to a human officer.

### 16.3 Action Semantics

| Action | Means | Does NOT Mean |
|---|---|---|
| Monitor | Continue routine oversight | "Safe" |
| Request clarification | Ask for specific information | "Suspicious" |
| Targeted verification | Request specific documents/data | "Wrongdoing" |
| Data completion + targeted verification | Get missing data AND verify | "Low risk" |
| Prioritize field verification | Schedule site inspection | "Confirmed issues" |
| Escalate for audit | Forward for formal review | "Criminal conduct" |

---

## 17. Explanation Schema

Every Risk Profile includes a structured explanation containing: work_id, overall_priority, priority_band, evidence_strength, data_coverage_pct, recommended_action, per-dimension detail (score, availability, assessable/not-assessable families, contributing families with PCD breakdown), data_coverage_detail (5 components), active_substantive_families, effective_independent_count, dependency_graph_components (anchors and non-anchors), ml_observation detail, top_signals_summary.

All explanations use observed values with explicit units. No causal/fraud language. ML labelled as "statistical observation." Missing data = "not in supplied export."

---

## 18. Human-in-the-Loop

Workflow: Stage 5 → Dashboard → Officer review → Outcome (VALID_CONCERN / FALSE_POSITIVE / NEEDS_FURTHER_INVESTIGATION / DATA_QUALITY_ISSUE) → Audit trail → Future threshold recalibration.

System MUST NOT: auto-close cases, auto-label as "fraudulent", auto-trigger punitive actions, overrule human decisions, prevent review of low-priority works, hide score reasons.

---

## 19. False Positive Feedback

Schema: `ReviewOutcome` with review_id, work_id, signal_type, family, outcome, reviewer_role, timestamp, reason, notes, evidence reference.

Feedback usage (future): FP counts inform threshold recalibration. FP patterns inform reliability weights. Persistent FPs annotated. System re-evaluates on each run.

---

## 20. Edge Cases

| # | Case | Behaviour |
|---|---|---|
| 1 | Zero combined signals (17 works) | All available dims=0, priority=0, strength=NONE, action=Monitor |
| 2 | One deterministic signal | PCD with 1 signal. Strength=LIMITED. |
| 3 | One ML signal only | Financial via ML. Strength=LIMITED. |
| 4 | ML A+B (21 works) | One family, max(A,B). |
| 5 | Deterministic + ML | Dependency graph applied. |
| 6 | 5 signals from one family | PCD: 1.0+0.30+0.10+0.10+0.10 = 1.60× primary. |
| 7 | Missing image (1,233 works) | Coverage reduced. Evidence score=0 (Data-Gap). Strength NOT increased. |
| 8 | Missing description (53 works) | Evidence score=0. Strength NOT increased. |
| 9 | Exp-Only (4,081) | Financial via ML-B. Compliance=null. Operational ✅. Relationship ✅. Evidence=null. Coverage=40%. Weight=60. |
| 10 | Sanc-Only (18,365) | Fin ✅, Comp ✅, Ops ✅. Rel=null. Evi=null. Coverage=20%. Weight=65. |
| 11 | Sanc+Exp (635) | Fin ✅(all 4), Comp ✅, Ops ✅, Rel ✅. Evi=null. Coverage=60%. Weight=80. |
| 12 | Sanc+Comp (2,997) | Fin ✅, Comp ✅, Ops ✅, Rel=null, Evi ✅. Coverage=60%/40%. Weight=85. |
| 13 | All-Three (3) | All 5 dims. Coverage=80% (all 3 have img=F). Weight=100. |
| 14 | NOT_SCORABLE ML (45 in A, 0 in B) | ML not active. No coverage reduction. |
| 15 | NOT_SCORABLE in A, scored in B (1 work) | ML assessable via Cohort B. |
| 16 | Assessed dim with zero signals | score=0 (not null). Weight in denominator. |
| 17 | Unavailable dim | score=null. Excluded from numerator and denominator. |
| 18 | High priority + weak evidence | Action = Targeted verification (not escalation). |
| 19 | High priority + low coverage (<40%) | Action = Data completion + targeted verification. |
| 20 | Strong deterministic without ML | High priority valid. ML supplementary, not required. |

---

## 21. Validation Tests (39 Tests)

### Category A: Mathematical / Unit Tests (T01–T11)

| # | Test | Assertion |
|---|---|---|
| T01 | Overall priority bounds | ∀ works: `0 ≤ priority ≤ 100` OR `priority is null` |
| T02 | Dimension score bounds | ∀ dim scores: `0 ≤ score ≤ 100` OR `null` |
| T03 | Family score bounds | ∀ family scores: `0 ≤ score ≤ 100` |
| T04 | Data coverage bounds | ∀ works: `0 ≤ coverage ≤ 100` |
| T05 | Evidence strength values | ∀ works: strength ∈ {NONE, LIMITED, MODERATE, STRONG} |
| T06 | Priority band values | ∀ works: band ∈ {LOW, MODERATE, HIGH, SERIOUS, INSUFFICIENT_DATA} |
| T07 | Weight sum = 100 | 25+20+20+15+20 = 100 |
| T08 | Sanc-Only renormalization | available_weight_sum = 65. priority = (fin×25+comp×20+ops×20)/65 |
| T09 | Exp-Only renormalization | available_weight_sum = 60. priority = (fin×25+ops×20+rel×15)/60 |
| T10 | Sanc+Comp renormalization | available_weight_sum = 85. priority = (fin×25+comp×20+ops×20+evi×20)/85 |
| T11 | All-dims weighted average | For All-Three: weight_sum=100. Standard weighted average. |

### Category B: Dataset Integrity Tests (T12–T21)

| # | Test | Assertion |
|---|---|---|
| T12 | Universe = 26,081 | len(works_master) = 26,081 |
| T13 | Source partition sums | 18,365+4,081+2,997+635+3 = 26,081 |
| T14 | Sanctioned total | source_sanctioned=True → 22,000 |
| T15 | Expenditure total | source_expenditure=True → 4,719 |
| T16 | Completed total | source_completed=True → 3,000 |
| T17 | S∩E = 638 | (S=T AND E=T) → 638 |
| T18 | S∩C = 3,000 | (S=T AND C=T) → 3,000 |
| T19 | All-Three = 3 | (S=T AND E=T AND C=T) → 3 |
| T20 | Sanc-Only coverage=20% | ∀ 18,365 Sanc-Only: coverage=20 |
| T21 | Exp-Only coverage=40% | ∀ 4,081 Exp-Only: coverage=40 |

### Category C: Dependency / Evidence-Strength Tests (T22–T35)

| # | Test | Assertion |
|---|---|---|
| T22 | ML → one family | All `ML_ANOMALY_SCORE` signals map to exactly ONE `ML_ANOMALY` family |
| T23 | ML A+B max rule | ∀ 21 overlap works: ML family uses `max(A_severity, B_severity)` |
| T24 | PCD 2-signal family | `family_score = sev1×1.0×rel + sev2×0.30×rel`, NOT `sev1×rel + sev2×rel` |
| T25 | PCD 5-signal cap | `family_score ≤ max_primary_contribution × 1.6` |
| T26 | Alert-count resistance | Synthetic: 5 correlated < 2 independent of higher severity |
| T27 | **One component → one anchor** | Each connected component $C_i$ has exactly ONE anchor ($m=1.00$). `assert len([f for f in C if f.is_anchor]) == 1` |
| T28 | **Worked 4-node test (ML+Timeline+Benchmark+Vendor)** | Active families = {ML, Timeline, Benchmark, Vendor} connected into 1 component. Anchor = Benchmark (1.00). Non-anchors = Timeline (0.50), Vendor (0.50), ML (0.50). `assert effective_independent_count == 1.00 + 3*0.50 == 2.50`. `assert effective_independent_count < 4.0` (pairwise/naive evaluation producing > 2.50 is strictly prohibited). |
| T29 | **Adding dependent cannot increase anchor count beyond one** | Given an existing connected component with 1 anchor, adding another active family with a dependency edge into that component merges into it: `assert len(anchors_after) == len(anchors_before) == 1`. The number of independent anchors cannot increase beyond one. |
| T30 | **Enforceable deterministic tie test** | For two candidate families $f_1, f_2$ in the same component with identical `family_score`, identical `max_severity`, and identical `max_reliability`, tie-breaking strictly evaluates `min(registry_order)`: `assert select_anchor([f1, f2]) == (f1 if f1.registry_order < f2.registry_order else f2)`. Deterministic across repeated evaluations. |
| T31 | **Non-anchor multiplier = 0.50** | Every non-anchor family in a connected component receives evidence multiplier $= 0.50$. `assert all(f.multiplier == 0.50 for f in component if not f.is_anchor)` |
| T32 | **Independent components = 1.00** | Families with no corroborating edges to active families form their own component ($|C|=1$) and contribute 1.00. `assert independent_family.multiplier == 1.00` |
| T33 | **No multiple credits across multiple connections** | A family connected to $k \ge 2$ other families in the same component belongs to that component once and contributes exactly once (1.00 if anchor, 0.50 if non-anchor). `assert family_contribution_count == 1` |
| T34 | Zero signals → NONE | ∀ 17 zero-combined-signal works: `assert evidence_strength == "NONE"` |
| T35 | DOC_COMPLETENESS excluded | Data-Gap signals (`EVIDENCE_IMAGE_UNAVAILABLE`, `MISSING_DESCRIPTION`) alone never form active evidence nodes: `assert "DOC_COMPLETENESS" not in graph.nodes` |

### Category D: Safety / Semantic Tests (T36–T39)

| # | Test | Assertion |
|---|---|---|
| T36 | No prohibited terminology | Grep outputs for "fraud", "corrupt", "guilty", "criminal", "probability of fraud", "collusion", "embezzlement", "misappropriation" → zero matches (excluding prohibition disclaimers) |
| T37 | Reproducibility | Two identical runs → bitwise-identical outputs |
| T38 | **Missing-data neutrality** | Adding EVIDENCE_IMAGE_UNAVAILABLE alone cannot increase Evidence dimension score. Adding MISSING_DESCRIPTION alone cannot increase Evidence dimension score. Neither can increase evidence strength. |
| T39 | **Removing substantive signal cannot increase dim score** | For any work: removing a fired substantive signal cannot increase that dimension's score |

### Replaced Tests (Part C)

The following v1.1 invariant was **removed** because it is not generally valid:

> ~~T24 (v1.1): "A Sanc-Only work with one HIGH signal MUST NOT have lower priority than an All-Three work with one MEDIUM signal."~~

This is invalid because different subpopulations have different available dimensions and denominators. A Sanc-Only work (denominator=65) and an All-Three work (denominator=100) are not directly comparable in the way this invariant assumed.

**Replacement valid invariants (incorporated above):**
- T01: Priority bounded [0,100].
- T08–T10: Renormalization verified per subpopulation.
- T38: Missing-data-neutrality.
- T39: Removing signal cannot increase score.
- Coverage does not affect priority (§12.1).
- Unavailable dimensions excluded from denominator (§14.2).

---

## 22. Stage 5B Implementation Contract

### 22.1 Pipeline Steps

```
STEP 1: SIGNAL LOADING
  Load deterministic + ML signals per work.

STEP 2: SEVERITY NORMALIZATION
  String severity → numeric. ML percentile → severity. A+B → max.

STEP 3: SIGNAL CLASSIFICATION
  Substantive / Informational / Data-Gap / ML-Statistical.

STEP 4: EVIDENCE FAMILY GROUPING
  Assign to families. Group by work_id → family_id.

STEP 5: INTRA-FAMILY PCD AGGREGATION
  Sort per §9.3. Apply PCD weights. family_score = min(100, Σ).

STEP 6: GLOBAL DEPENDENCY GRAPH
  Build graph of active families per work.
  Find connected components. Select anchors. Assign multipliers.

STEP 7: DIMENSION SCORING
  Sum effective family contributions per dimension.
  Determine availability. Apply caps.

STEP 8: DATA COVERAGE
  5 binary components × 20.

STEP 9: EVIDENCE STRENGTH
  Count effective independent families from global components.
  Classify NONE/LIMITED/MODERATE/STRONG.

STEP 10: OVERALL PRIORITY
  Renormalize over available dimensions.

STEP 11: PRIORITY BAND
  Map to LOW/MODERATE/HIGH/SERIOUS.

STEP 12: RECOMMENDED ACTION
  Apply matrix (§16.1).

STEP 13: EXPLANATION GENERATION
  Structured per §17. Include dependency graph components.

STEP 14: OUTPUT
  risk_profiles.csv, risk_profiles_detail.json, risk_profile_summary.json
```

### 22.2 Output Files

| File | Description |
|---|---|
| `data/features/risk_profiles.csv` | Per-work: work_id, overall_priority, priority_band, evidence_strength, data_coverage_pct, financial_score, compliance_score, operational_score, relationship_score, evidence_score, recommended_action, active_family_count, effective_independent_count, total_signal_count, ml_observation_present |
| `data/features/risk_profiles_detail.json` | Full structured explanations per §17 |
| `data/features/risk_profile_summary.json` | Aggregate statistics |

### 22.3 New/Modified Files

| Action | File |
|---|---|
| [NEW] | `backend/services/evidence_fusion.py` |
| [NEW] | `backend/services/run_evidence_fusion.py` |
| [NEW] | `backend/tests/test_evidence_fusion.py` |
| [MODIFY] | `backend/models/schemas.py` |
| [MODIFY] | `data/features/FEATURE_DICTIONARY.md` |
| [NEW] | `data/features/risk_profiles.csv` |
| [NEW] | `data/features/risk_profiles_detail.json` |
| [NEW] | `data/features/risk_profile_summary.json` |

---

## 23. Configuration Parameters

```python
DIMENSION_WEIGHTS = {"financial": 25, "compliance": 20, "operational": 20,
                     "relationship": 15, "evidence": 20}

SEVERITY_SCORES = {"VERY_HIGH": 90, "HIGH": 70, "MEDIUM": 45, "LOW": 25, "INFO": 10}

RELIABILITY_MULTIPLIERS = {"R1": 1.0, "R2": 0.9, "R3": 0.8, "R4": 0.6}

SIGNAL_RELIABILITY = {
    "SANCTIONED_WITHOUT_ACTIVITY": "R2", "SANCTION_DELAY_OBSERVATION": "R1",
    "PEER_COST_DEVIATION": "R3", "EXPENDITURE_WITHOUT_COMPLETION": "R2",
    "STATUS_SYNC_OBSERVATION": "R2", "REPEATED_VENDOR_ENGAGEMENT": "R2",
    "EVIDENCE_IMAGE_UNAVAILABLE": "R1", "HIGH_UTILISATION": "R2",
    "MISSING_DESCRIPTION": "R1", "COMPLETION_AMOUNT_MISMATCH": "R1",
    "SAME_DAY_SANCTION_OBSERVATION": "R1", "ML_ANOMALY_SCORE": "R4",
}

PCD_WEIGHTS = [1.0, 0.30, 0.10]  # 3rd+ use PCD_WEIGHTS[-1]

DEPENDENCY_DISCOUNT = 0.50

CORROBORATING_PAIRS = [
    ("ML_ANOMALY", "TIMELINE_COMPLIANCE"),
    ("ML_ANOMALY", "FINANCIAL_BENCHMARK"),
    ("ML_ANOMALY", "VENDOR_CONCENTRATION"),
    ("STATUS_CONSISTENCY", "ACTIVITY_STALL"),
]

PRIORITY_BANDS = {"LOW": (0, 29), "MODERATE": (30, 49),
                  "HIGH": (50, 69), "SERIOUS": (70, 100)}

EVIDENCE_STRENGTH_THRESHOLDS = {"STRONG": 3.0, "MODERATE": 2.0, "LIMITED": 0.5, "NONE": 0.0}

FAMILY_REGISTRY_ORDER = {
    "TIMELINE_COMPLIANCE": 1, "STATUS_CONSISTENCY": 2, "FINANCIAL_BENCHMARK": 3,
    "FINANCIAL_UTILISATION": 4, "FINANCIAL_MISMATCH": 5, "ML_ANOMALY": 6,
    "ACTIVITY_STALL": 7, "VENDOR_CONCENTRATION": 8, "DOC_COMPLETENESS": 9,
}

SIGNAL_REGISTRY_ORDER = {
    "SANCTION_DELAY_OBSERVATION": 1, "SAME_DAY_SANCTION_OBSERVATION": 2,
    "STATUS_SYNC_OBSERVATION": 3, "PEER_COST_DEVIATION": 4,
    "HIGH_UTILISATION": 5, "COMPLETION_AMOUNT_MISMATCH": 6,
    "ML_ANOMALY_SCORE": 7, "SANCTIONED_WITHOUT_ACTIVITY": 8,
    "EXPENDITURE_WITHOUT_COMPLETION": 9, "REPEATED_VENDOR_ENGAGEMENT": 10,
    "EVIDENCE_IMAGE_UNAVAILABLE": 11, "MISSING_DESCRIPTION": 12,
}
```

---

## 24. Limitations

1. No ground truth (all thresholds by engineering judgment).
2. Export window bias.
3. No physical progress data.
4. Evidence dimension dormant (no substantive signals).
5. Limited relationship intelligence (vendor only).
6. Predictive risk deferred.
7. Citizen verification future-only.
8. Coarse coverage components (binary).
9. Provisional reliability weights.
10. Dependency classifications are engineering judgments, not empirical correlations.
11. Evidence dimension dilution for Sanc+Comp and All-Three works.
12. Zero works with 100% data coverage in current dataset.

---

## 25. Terminology / Safety

Prohibited in output: fraud, fraudulent, corrupt/corruption, guilty, criminal, probability of fraud, fraud score, likelihood of misconduct, collusion, embezzlement, misappropriation.

Acceptable: anomaly, deviation, unusual pattern, statistically unusual, irregularity, flagged for review, priority score, risk level, evidence strength, repeated vendor relationship.

---

## 26. Self-Audit (Part K)

### 26.1 What Changed from v1.1

| Change | Section |
|---|---|
| Global evidence-dependency graph replaces pairwise discounts | §8 |
| Connected-component anchor selection algorithm | §8.3 |
| Worked 4-node test added (ML+Timeline+Benchmark+Vendor → count=2.50) | §8.4, T28 |
| Enforceable rule: adding dependent cannot increase anchor count beyond 1 | §8.6, T29 |
| Enforceable deterministic tie test on fixed registry order | §8.3, T30 |
| Sanc+Comp corrected to 4 dimensions (weight 85) | §11.3 |
| All-Three image=True verified as 0 (coverage=80%) | §12.3 |
| Invalid invariant T24 removed and replaced | §21, Part C |
| Evidence dimension: frozen name EVIDENCE restored | §5.4 |
| ACTIVITY_STALL observation-based semantics | §5.3 |
| Recommended action guidance notes | §16.2 |
| ML→Financial labelled as governance mapping | §11.4 |
| Test suite reorganized (4 categories, 39 tests) | §21 |

### 26.2 What Was Intentionally Preserved

5 dimensions, weights (25/20/20/15/20), PCD weights, reliability values, dependency multiplier 0.50, one ML family, evidence strength concept, human-in-loop, action categories, safety policy, Stage 3 definitions, Stage 4B methodology, coverage arithmetic (18,365 Sanc-only, 4,081 Exp-only, 1,767 Sanc+Comp img, 1,230 Sanc+Comp no-img, 635 Sanc+Exp, 3 All-Three no-img; total 26,081).

### 26.3 Final Consistency Confirmations

| # | Item | Status | Verification |
|---|---|:---:|---|
| 1 | **Zero Pairwise-Only Logic** | ✅ CONFIRMED | No pairwise-only dependency calculation remains anywhere in the methodology. |
| 2 | **Global Component Authoritative** | ✅ CONFIRMED | Active evidence families = graph nodes. Dependencies = connected components. Exactly 1 anchor (1.00) per component. Non-anchors = 0.50. Independent = 1.00. No multiple credits across connections. |
| 3 | **Coverage Arithmetic Unchanged** | ✅ CONFIRMED | 18,365 Sanc-only (20%), 4,081 Exp-only (40%), 1,767 Sanc+Comp image (60%), 1,230 Sanc+Comp no-image (40%), 635 Sanc+Exp (60%), 3 All-Three no-image (80%). Total = 26,081. |
| 4 | **Frozen EVIDENCE Dimension Name** | ✅ CONFIRMED | Preserved as EVIDENCE. Neutral to missing-data signals. Evidence score = 0 in prototype. |
| 5 | **Missing Data Neutrality** | ✅ CONFIRMED | Missing-image and missing-description signals do not increase substantive Evidence risk or Evidence Strength. |
| 6 | **HIGH + LIMITED Action Mapping** | ✅ CONFIRMED | Maps to Targeted verification. Not every HIGH case requires STRONG evidence. |
| 7 | **Stage 3 Untouched** | ✅ CONFIRMED | No modifications to Stage 3 code, engine, or `monitoring_signals.csv`. |
| 8 | **Stage 4B Untouched** | ✅ CONFIRMED | No modifications to Stage 4B models, scripts, or ML anomaly CSVs. |
| 9 | **Stage 5B Not Implemented** | ✅ CONFIRMED | Zero production Python code, zero CSV/JSON risk profiles generated. |
| 10 | **No Data Fabricated** | ✅ CONFIRMED | All counts and properties strictly derived from actual canonical data files. |

---

## 27. Assumptions (Explicit)

| # | Assumption | Classification |
|---|---|---|
| 1 | Five dimensions with weights 25/20/20/15/20 | SPEC-MANDATED |
| 2 | Priority bands 0–29/30–49/50–69/70–100 | SPEC-MANDATED |
| 3 | Severity scores 90/70/45/25/10 | PROVISIONAL |
| 4 | Reliability multipliers 1.0/0.9/0.8/0.6 | PROVISIONAL |
| 5 | PCD weights 1.0/0.30/0.10 | PROVISIONAL |
| 6 | Dependency discount 0.50 | PROVISIONAL |
| 7 | ML → Financial dimension (governance mapping) | RECOMMENDED |
| 8 | Data-Gap signals don't contribute to risk/strength | RECOMMENDED |
| 9 | Action considers strength + coverage, not just priority | SPEC-MANDATED |
| 10 | All 26,081 works receive Risk Profile | RECOMMENDED |
| 11 | Evidence dimension dormant in prototype | OBSERVED |
| 12 | Dependency classifications are engineering judgments | ACKNOWLEDGED |
| 13 | Global connected-component model prevents ML double-counting | DESIGN DECISION |
| 14 | Sanc+Comp has 4 available dimensions (weight 85) | VERIFIED |
