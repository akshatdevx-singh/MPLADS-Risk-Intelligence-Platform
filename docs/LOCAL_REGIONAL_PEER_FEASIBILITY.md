# Feasibility Audit: Local & Regional Peer Cost Benchmarking

**Project:** MPLADS Risk Intelligence & Early Warning Platform  
**Document ID:** AUDIT-PEER-FEASIBILITY-2026-01  
**Status:** READ-ONLY FEASIBILITY REPORT (NO CODE/DATA/MODEL CHANGES)  
**Date:** September 5, 2026  
**Auditor:** Senior ML Engineer & Government Data Systems Architect  

---

## Executive Summary

This feasibility audit investigates whether the current peer-cost benchmarking methodology (`State + Work Category`, $N \ge 5$) can and should be refined to more localized geographic boundaries (e.g., District, Parliamentary Constituency, or sub-state regions like West/Central/East Uttar Pradesh).

### Key Findings
1. **No Explicit District/Region Columns:** The official MoSPI datasets contain **zero** columns for `District`, `Block`, `Village`, `Location`, or coordinates (`latitude`/`longitude`). Sub-state regional zones (e.g., *West UP / Purvanchal / Central UP*) **do not exist** anywhere in the data and cannot be derived without importing an external non-MPLADS administrative mapping.
2. **IDA as Statutory District Proxy:** The `IDA` (Implementing District Authority) field exists across **100% of all 26,081 records** with 0% missing values. It explicitly encodes the administrative district authority (e.g., `Ahmedabad(DISTRICT COLLECTOR AHMADABAD_IDA)` $\rightarrow$ `Ahmedabad`). From this, **669 unique districts** are deterministically extractable.
3. **High Statistical Viability of District Benchmarking:** At `District + Work Category`, **98.02% of sanctioned works (21,565 / 22,000)** achieve $N \ge 5$ peer sample sizes, with only 1.98% (435 works) requiring fallback to the State level.
4. **Severe State-Level Cost Distortions in Large States:** In Uttar Pradesh, district median costs vary by **120.14×**—from ₹19,199 in Rae Bareli and ₹20,900 in Jaunpur (dominated by micro solar light installations) to ₹14.86 Lakh in Agra and ₹23.07 Lakh in Mahrajganj. State-level comparison introduces significant noise:
   - **1,468 works** flagged as cost outliers (> +100%) at the State level are actually **completely normal** ($\le +40\%$) within their local district.
   - **410 works** appearing normal at the State level are **severe local outliers** (> +100%) masked by high-cost districts elsewhere.
5. **Constituency is Unsuitable as Primary Boundary:** 60.4% of parliamentary constituencies span multiple administrative districts with differing Public Works Department (PWD) Schedule of Rates (SOR). Furthermore, single-MP constituencies create an "insular echo chamber" where an MP who uniformly approves high-value grants normalizes their own costs ($0\%$ deviation).
6. **Verdict & Recommendation:** Keep current frozen Stage 2–5 artifacts intact for the immediate SIH evaluation. Adopt a **2-Tier Hierarchical Fallback Model (`District + Work Category` $\rightarrow$ fallback to `State + Work Category` when $N < 5$)** as an approved Phase 2 enhancement.

---

## A. Current Peer Methodology

The existing frozen baseline in Stage 2/3 and Stage 5A operates as follows:
- **Grouping Key:** `State + Work Category` (e.g., `Gujarat` + `Normal/Others`).
- **Target Population:** Works with valid sanction amounts ($N = 22,000$ works out of 26,081 total canonical works; 4,081 works originate purely from expenditure logs and have no sanction records).
- **Statistical Measures:**
  - Median ($\tilde{x}$)
  - First Quartile ($Q_1$, 25th percentile)
  - Third Quartile ($Q_3$, 75th percentile)
  - Interquartile Range ($IQR = Q_3 - Q_1$)
- **Sample Threshold:** Minimum peer sample size $N \ge 5$.
- **Deviation Formula:**
  $$\text{Cost Deviation \%} = \frac{\text{Sanction Amount} - \text{Peer Median}}{\text{Peer Median}} \times 100$$
- **Current Coverage:** 
  - Total cohorts: **75**
  - Works covered with $N \ge 5$: **21,955 works (99.80%)**
  - Insufficient peer works ($N < 5$): **45 works (0.20%)**
  - Unassessed works (including unsanctioned expenditure-only records): **4,126 works**

---

## B. Available Location Fields Across Official Datasets

A systematic audit across all raw and processed CSVs yielded the following inventory:

| Dataset | Total Records | Available Location-Related Fields | Dropped / Missing Location Fields |
| :--- | :--- | :--- | :--- |
| **`works_master.csv`** | 26,081 | `state`, `ida`, `constituency` | No `district`, `block`, `village`, `lat`, `lon` |
| **`Works Sanctioned.csv`** (Raw) | 22,001 | `State`, `IDA`, `Constituency` | None dropped in ingestion |
| **`Expenditure CSV`** (Raw) | 6,001 | `State`, `IDA`, `Constituency` | None dropped in ingestion |
| **`Works Completed.csv`** (Raw) | 3,001 | `State`, `IDA`, `Constituency` | None dropped in ingestion |
| **`works_sanctioned_cleaned.csv`** | 22,000 | `state`, `ida`, `constituency` | Canonical normalized equivalents |
| **`expenditure_cleaned.csv`** | 6,000 | `state`, `ida`, `constituency` | Canonical normalized equivalents |
| **`works_completed_cleaned.csv`** | 3,000 | `state`, `ida`, `constituency` | Canonical normalized equivalents |

---

## C. Data Quality & Completeness of Location Fields

| Field Name | Completeness | Unique Cardinality | Top Values / Format | Usability & Observations |
| :--- | :--- | :--- | :--- | :--- |
| **`state`** | 26,081 / 26,081 (**100.00%**) | 34 States / UTs | Uttar Pradesh (6,583), West Bengal (1,993), Madhya Pradesh (1,926), Gujarat (1,692) | Clean, standardized state names. |
| **`ida`** | 26,081 / 26,081 (**100.00%**) | 671 raw strings (669 unique districts) | `JAUNPUR(DISTRICT MAGISTRATE JAUNPUR_IDA)` (1,015), `South 24 Parganas(...)` (420) | High consistency. Always contains the district administrative office prefix. |
| **`constituency`** | 26,081 / 26,081 (**100.00%**) | 508 Constituencies | `MACHHLISHAHR(SC)` (747), `JAUNPUR` (495), `GIRIDIH` (453), `KAUSHAMBI(SC)` (407) | 100% present, but represents political, not administrative/cost boundaries. |
| **`district`** | **0.00%** explicit | N/A | Absent as an explicit column | Extractable from `ida` with 100% deterministic success. |
| **`block` / `village`** | **0.00%** | N/A | Absent as structured columns | Only appears as unstructured noisy text in `work_description`. |
| **`lat` / `lon`** | **0.00%** | N/A | Completely absent | Geographic distance-based clustering cannot be done from raw data. |

---

## D. District-Level Feasibility Analysis

### 1. Extraction Feasibility
Under MPLADS guidelines, works are sanctioned, tendered, and disbursed by the **Implementing District Authority (IDA)**, headed by the District Magistrate (DM), District Collector (DC), or Deputy Commissioner.

In all 26,081 records, the `ida` field follows a standardized pattern:
$$\text{Prefix(OFFICE\_NAME\_IDA)} \implies \text{District} = \text{Prefix}$$
*Example:* `Ahmedabad(DISTRICT COLLECTOR AHMADABAD_IDA)` $\rightarrow$ `Ahmedabad`.

### 2. Statistical Sample Sizes
- **Unique Cohorts (`District + Work Category`):** 730
- **Total Sanctioned Works:** 22,000
- **Works with $N \ge 5$:** **21,565 works (98.02%)**
- **Works with $N < 5$:** **435 works (1.98%)**
- **Cohort Size Distribution:** Min = 1, 25th percentile = 3.0, **Median = 12.5**, Mean = 30.1, 75th percentile = 39.8, Max = 919.
- **Singletons ($N = 1$):** 118 cohorts (16.16% of cohorts, representing only 0.54% of works).

### 3. Verdict on District-Level Benchmarking
**Highly Feasible and Technically Superior.** It directly maps to the statutory jurisdiction that approves technical estimates and applies district PWD Schedule of Rates (SOR).

---

## E. Constituency-Level Feasibility Analysis

### 1. Structural Obstacles
While `constituency` has 100% fill rate and 508 unique values, it possesses severe limitations as a cost peer boundary:
1. **Cross-District Boundary Inconsistency:** In India, Parliamentary Constituencies do not align with administrative districts. In our dataset, **307 out of 508 constituencies (60.4%) span across 2 to 11 different districts**:
   - *Constituency `ADILABAD(ST)`:* Spans 3 districts (`Nirmal`, `ADILABAD`, `KUMURAM BHEEM ASIFABAD`).
   - *Constituency `AHMEDABAD EAST`:* Spans 2 districts (`Ahmedabad`, `GANDHINAGAR`).
   - *Constituency `AGRA(SC)`:* Spans 2 districts (`AGRA`, `ETAH`).
   Because cost norms and PWD Schedule of Rates are set at the **District/State level**, not the Parliamentary Constituency level, pooling cross-district works under a political constituency introduces administrative mismatch.
2. **Circular Normalization ("Echo Chamber Bias"):** In single-MP constituencies where an MP issues batch recommendations of uniform amounts, the constituency peer group normalizes the MP's own behavior.
   - *Empirical Evidence (Example 10):* In `VAISHALI` (Bihar), an MP recommended 11 identical school library projects of ₹50.00 Lakh each. Under `Constituency + Work Category`, the median is exactly ₹50.00 Lakh, yielding **0.00% deviation**, masking a project that is +239% above the District median and +670% above the State median!
3. **Rajya Sabha and Nominated MPs:** Rajya Sabha MPs and MPs from single-constituency states/UTs have their constituency recorded as the state name (e.g., `SIKKIM`, `CHANDIGARH`), making constituency-level analysis redundant or conflicting.

### 2. Verdict on Constituency-Level Benchmarking
**Not Recommended.** It introduces political bias and circular normalization without aligning with statutory PWD cost schedules.

---

## F. West / Central / East Uttar Pradesh Feasibility Analysis

### 1. Data Grounding Audit
- Does `works_master.csv` contain a regional column? **NO.**
- Does raw `Works Sanctioned.csv` contain a regional column? **NO.**
- Do terms like "Purvanchal", "Paschimanchal", "Bundelkhand", "Awadh", "West UP", or "East UP" exist in administrative headers? **NO.** (Only 38 incidental mentions in the free-text description of 26,081 works).

### 2. Conclusion on Internal Derivation
A sub-state regional classification **CANNOT be derived from existing dataset fields without inventing or fabricating data**. 

### 3. External Methodology Mapping (Reference Only)
If explicitly introduced in a future phase via an external published standard (e.g., Uttar Pradesh Planning Commission / NSSO 4-Region Classification):
- **Western UP (Paschimanchal):** 30 districts (Agra, Aligarh, Meerut, Ghaziabad, Gautam Buddha Nagar, Moradabad, Bareilly, etc.)
- **Central UP (Madhyanchal / Awadh):** 10 districts (Lucknow, Kanpur Nagar, Kanpur Dehat, Sitapur, Unnao, Barabanki, Rae Bareli, etc.)
- **Eastern UP (Purvanchal):** 28 districts (Varanasi, Jaunpur, Azamgarh, Gorakhpur, Ghazipur, Ballia, Prayagraj, etc.)
- **Bundelkhand:** 7 districts (Jhansi, Banda, Chitrakoot, Mahoba, Hamirpur, Jalaun, Lalitpur)

While socio-economically sound, implementing this requires maintaining external non-MoSPI reference tables, which violates the strict self-containment of the frozen data pipeline. Furthermore, **pure District-level benchmarking captures all regional differences automatically** without requiring arbitrary regional boundaries.

---

## G. Comprehensive Sample-Size & Cohort Analysis

Comparison of possible peer hierarchies across all 22,000 sanctioned works:

| Hierarchy | Total Cohorts | Works Covered ($N \ge 5$) | Works with $N < 5$ | Cohort Median Size | Largest Cohort Size | Singletons ($N=1$) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **State + Work Category** (Current) | 75 | 21,955 (99.80%) | 45 (0.20%) | 14.0 | 5,604 (UP Normal) | 8 (10.67%) |
| **District + Work Category** | 730 | 21,565 (98.02%) | 435 (1.98%) | 12.5 | 919 (Jaunpur Normal) | 118 (16.16%) |
| **Constituency + Work Category** | 561 | 21,629 (98.31%) | 371 (1.69%) | 19.0 | 737 (Machhlishahr) | 77 (13.73%) |
| **District $\rightarrow$ Fallback State** | 730 + 75 | **21,955 (99.80%)** | 45 (0.20%) | 12.5 (Dist) | 919 (Dist) | 0 (All fell back) |
| **3-Tier: District $\rightarrow$ Const $\rightarrow$ State**| Multi | **21,955 (99.80%)** | 45 (0.20%) | 12.5 (Dist) | 919 (Dist) | 0 (All fell back) |

### Breakdown of Fallback Coverage under `District + Category` $\rightarrow$ `State + Category`:
- **Direct District Match ($N \ge 5$):** 21,565 works (**98.02%**)
- **State Fallback Match ($N < 5$ locally, but $N \ge 5$ at State):** 390 works (**1.77%**)
- **True Insufficient Peers ($N < 5$ at both District and State):** 45 works (**0.20%**)

---

## H. Ten Real Comparison Examples: State vs. Local Peer Median

The table below examines 10 real projects where the current `State + Category` baseline identified large cost deviations:

| # | Canonical Work ID | State & District | Category & Sanction | State Median ($N$) & Dev % | District Median ($N$) & Dev % | Diff (Dist - State) | Anomaly Verdict |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **1** | `WS/MP18058/2025-2026/161044` | Gujarat / VADODARA | Normal/Others<br/>₹49,46,073 | ₹2,98,992 ($N=1,372$)<br/>**+1,554.25%** | ₹4,48,700 ($N=59$)<br/>**+1,002.31%** | -551.94% pts | **Severe Outlier in Both** (Remains flagship anomaly) |
| **2** | `WS/MP18201/2024-2025/141045` | UP / BUDAUN | Normal/Others<br/>₹4,64,70,400 | ₹2,06,970 ($N=5,604$)<br/>**+22,352.72%** | ₹6,76,000 ($N=60$)<br/>**+6,774.32%** | -15,578.4% pts | **Extreme Outlier in Both** |
| **3** | `WS/MP507/2024-2025/170558` | UP / SITAPUR | Normal/Others<br/>₹2,83,10,620 | ₹2,06,970 ($N=5,604$)<br/>**+13,578.61%** | ₹1,74,797 ($N=76$)<br/>**+16,096.28%** | +2,517.67% pts | **Extreme Outlier in Both** |
| **4** | `WS/MP18055/2024-2025/173052` | Gujarat / PANCH MAHALS | Normal/Others<br/>₹50,00,000 | ₹2,98,992 ($N=1,372$)<br/>**+1,572.28%** | ₹2,00,000 ($N=42$)<br/>**+2,400.00%** | +827.72% pts | **Extreme Outlier in Both** |
| **5** | `WS/MP18249/2025-2026/153603` | West Bengal / North 24 Parganas | Normal/Others<br/>₹2,00,00,000 | ₹3,76,975 ($N=1,832$)<br/>**+5,205.40%** | ₹4,40,000 ($N=100$)<br/>**+4,445.45%** | -759.95% pts | **Extreme Outlier in Both** |
| **6** | `WS/MP18249/2025-2026/153601` | West Bengal / North 24 Parganas | Normal/Others<br/>₹2,00,00,000 | ₹3,76,975 ($N=1,832$)<br/>**+5,205.40%** | ₹4,40,000 ($N=100$)<br/>**+4,445.45%** | -759.95% pts | **Extreme Outlier in Both** |
| **7** | `WS/MP443/2024-2025/138721` | MP / RAJGARH | Normal/Others<br/>₹1,61,77,075 | ₹2,59,942 ($N=1,677$)<br/>**+6,123.34%** | ₹1,00,000 ($N=99$)<br/>**+16,077.07%** | +9,953.73% pts | **Extreme Outlier in Both** |
| **8** | `WS/MP644/2024-2025/151181` | MP / REWA | Normal/Others<br/>₹38,37,900 | ₹2,59,942 ($N=1,677$)<br/>**+1,376.44%** | ₹6,43,044 ($N=35$)<br/>**+496.83%** | -879.61% pts | **Extreme Outlier in Both** |
| **9** | `WS/MP18040/2024-2025/157800` | Bihar / MUZAFFARPUR | Normal/Others<br/>₹50,00,000 | ₹6,49,100 ($N=1,113$)<br/>**+670.30%** | ₹14,74,335 ($N=28$)<br/>**+239.14%** | -431.16% pts | **Severe Outlier in Both** |
| **10** | `WS/MP317/2024-2025/144816` | Bihar / MUZAFFARPUR | Normal/Others<br/>₹50,00,000 | ₹6,49,100 ($N=1,113$)<br/>**+670.30%** | ₹14,74,335 ($N=28$)<br/>**+239.14%** | -431.16% pts | **Severe Outlier in Both** (Constituency median falsely gives 0%) |

---

## I. In-Depth Analysis of Uttar Pradesh: The 120× Distortion Problem

Uttar Pradesh accounts for **6,583 works** (5,635 sanctioned works across 72 districts). An empirical evaluation of district medians demonstrates that the statewide median (₹2,06,970) creates severe systemic distortion:

```text
Mahrajganj:          ₹23,06,546 (N=23)  ████████████████████████████████ 11.1x State Median
Firozabad:           ₹18,10,940 (N=20)  █████████████████████████ 8.7x State Median
Agra:                ₹14,86,280 (N=64)  ████████████████████ 7.2x State Median
Hathras:             ₹14,10,122 (N=17)  ███████████████████ 6.8x State Median
Gautam Buddha Nagar:  ₹9,97,341 (N=31)  ██████████████ 4.8x State Median
-----------------------------------------------------------------------------------------
Statewide UP Median:  ₹2,06,970 (N=5604) ─── BASELINE BENCHMARK
-----------------------------------------------------------------------------------------
Ambedkar Nagar:       ₹1,07,900 (N=113) █ 0.52x State Median
Kaushambi:              ₹73,926 (N=238) █ 0.36x State Median
Pratapgarh:             ₹50,800 (N=209) ▌ 0.25x State Median
Jaunpur:                ₹20,900 (N=923) ▎ 0.10x State Median (Micro Solar Light Grants)
Rae Bareli:             ₹19,199 (N=100) ▎ 0.09x State Median
```

- **Ratio of Highest to Lowest District Median:** $\frac{₹23,06,546}{₹19,199} = \mathbf{120.14\times}$.
- **Structural Driver:** In Eastern UP (Jaunpur, Varanasi, Pratapgarh), MPs routinely recommend hundreds of small-ticket individual installations (solar lights, handpumps) at ₹20,000–₹50,000. Because Jaunpur alone has 923 works, these micro-works pull down the statewide median to ₹2.07 Lakh.
- **Consequence:** 
  1. A standard ₹10 Lakh community hall in Agra or Gautam Buddha Nagar is flagged as a $+380\%$ cost anomaly against the UP statewide median.
  2. A ₹2 Lakh work in Jaunpur (which is a **10× cost outlier** relative to its local peer norm of ₹20,900) goes undetected because it sits right at the statewide median.

---

## J. Impact on False Positives & False Negatives

When evaluated on the entire sanctioned corpus:

### 1. False Positive Reduction (1,468 Works Restored to Normal)
- **1,468 works** flagged as outliers ($> +100\%$ deviation) under `State + Category` are within normal bounds ($\le +40\%$) under `District + Category`.
- *Example:* In Andhra Pradesh (`Alluri Sitharama Raju` district), street light packages are sanctioned at ₹13,94,400. Compared to the AP State median (₹4,82,850), they show **+188.79% deviation** (flagged as anomalous). However, within the district, all 17 street light works are exactly ₹13,94,400 (**0.00% district deviation**).

### 2. Hidden Outlier Discovery (410 Masked Anomalies Uncovered)
- **410 works** categorized as normal ($\le +40\%$) under the statewide median are revealed to be **severe local outliers ($> +100\%$)** relative to their district peers.
- *Example:* In Kheda, Gujarat (`WS/MP005/2025-2026/164333`), a ₹4,00,000 drinking water installation is only **+33.78%** above the Gujarat state median (₹2,98,993), but is **+102.22%** above the Kheda district median (₹1,97,806, $N=110$).

---

## K. Recommended Peer Hierarchy

The optimal architecture is a **2-Tier Hierarchical Fallback Engine**:

```mermaid
flowchart TD
    A["Sanctioned Work<br/>(Sanction Amount X)"] --> B["Extract District from IDA<br/>(e.g., Ahmedabad)"]
    B --> C{"Check District + Category Cohort<br/>Sample Size N >= 5?"}
    C -- "YES (98.02% of works)" --> D["Calculate District Peer Metrics<br/>(Median, Q1, Q3, IQR)"]
    C -- "NO (1.98% of works)" --> E{"Check State + Category Cohort<br/>Sample Size N >= 5?"}
    E -- "YES (1.77% of works)" --> F["Calculate State Peer Metrics<br/>(Fallback Benchmark)"]
    E -- "NO (0.20% of works)" --> G["Mark INSUFFICIENT_PEERS<br/>(Suppress Deviation Signal)"]
    D --> H["Output Cost Deviation %<br/>+ Benchmark Scope: 'DISTRICT'"]
    F --> I["Output Cost Deviation %<br/>+ Benchmark Scope: 'STATE_FALLBACK'"]
```

### Why This Hierarchy is Optimal:
1. **Preserves 99.80% total assessment coverage** while elevating 98.02% of works to accurate local district standards.
2. **Avoids constituency political boundary defects** and circular normalization.
3. **Requires 0 external lookup tables**—derives 100% of spatial metadata from official `IDA` values already present in the dataset.

---

## L. Implementation Decision: Now vs. Future Scope

### Verdict: KEEP AS FUTURE SCOPE (Phase 2 Post-Evaluation)

**Reasons Not to Implement Now:**
1. **Frozen Benchmark Invariance:** All current test suites (171 backend tests, 25 frontend tests), baseline hashes, and Isolation Forest training features rely on the Stage 2/3 frozen benchmark columns in `works_master.csv`.
2. **ML Contamination & Pipeline Coupling:** The Sanctioned Isolation Forest model (`ml/artifacts/isolation_forest_sanctioned.joblib`) uses `signed_log1p(cost_deviation_percentage)` as Feature 3. Recalculating cost deviations at the district level would invalidate the frozen ML model artifacts, requiring retraining and end-to-end regression re-audits.
3. **Zero Risk to Immediate SIH Demonstration:** The flagship demonstration cases (such as Vadodara Paver Block `WS/MP18058/2025-2026/161044`) remain extreme outliers under both State (+1,554%) and District (+1,002%) benchmarks. The current system is 100% stable, fully passing all tests, and ready for jury review.

---

## M. Technical Implementation Roadmap (If Approved Later)

If approved for Phase 2, the exact sequence of engineering steps required would be:

1. **`backend/services/evidence_fusion.py` & Ingestion Pipeline:**
   - Add regex parser `extract_district_from_ida(ida_str)` to ingestion utilities.
   - Update `calculate_peer_benchmarks()` to compute group metrics by `['district', 'work_category']` where $N \ge 5$, falling back to `['state', 'work_category']`.
   - Add new schema metadata fields: `peer_level` (`"DISTRICT"` vs `"STATE"`), `peer_district_name`, and `peer_count`.
2. **Feature Store Update (`works_master.csv`):**
   - Regenerate Stage 2 feature columns with the fallback values.
3. **Machine Learning Pipeline (`ml/isolation_forest.py`):**
   - Retrain `isolation_forest_sanctioned.joblib` with the updated deviation distributions.
   - Update `ml/artifacts/training_metadata.json` and `feature_transforms.json`.
4. **Backend API Models (`backend/models/schemas.py`):**
   - Expose `peer_level` in `WorkDetailResponse` and `WorkListItemResponse`.
5. **Frontend UI Components (`frontend/src/components/detail/WhyPrioritizedSection.tsx`):**
   - Display benchmark scope tag: e.g., *"Compared to 59 peers in Vadodara District (Median: ₹4.49 Lakh)"* instead of generic State median.

---

## Final Verification Checklist

- **Current methodology remains unchanged:** **YES**
- **Files modified:** Only [`docs/LOCAL_REGIONAL_PEER_FEASIBILITY.md`](file:///c:/Users/user/Desktop/MPLAD/docs/LOCAL_REGIONAL_PEER_FEASIBILITY.md)
- **Git status:** Working tree contains only the newly authored audit report
- **Primary limitation preventing regional sub-state benchmarking:** Absence of region/zone fields in official MoSPI datasets, necessitating external mapping lookup tables; however, **District-level benchmarking via IDA is 98.02% viable and requires no external data.**
