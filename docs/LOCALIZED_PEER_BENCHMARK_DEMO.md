# Phase 2 Demonstration: Localized Administrative District Peer Benchmarking

**Project:** MPLADS Risk Intelligence & Early Warning Platform  
**Document ID:** DEMO-LOCALIZED-PEER-2026-01  
**Status:** IMPLEMENTED (PARALLEL PHASE 2 DEMONSTRATION FEATURE)  
**Date:** September 5, 2026  
**Auditor / Architect:** Senior ML Engineer & Government Data Systems Architect  

---

## Executive Overview

This document specifies the **Phase 2 Localized Peer Benchmarking Demonstration** implemented as a parallel, read-only analytical feature.

> [!IMPORTANT]
> **Production Baseline Invariance Guarantee:**  
> The current production Priority Score, 5 risk dimensions, 25% financial weight, Stage 2–5 frozen artifacts, and Isolation Forest models **remain 100% untouched and identical**.  
> The localized benchmark is evaluated in parallel to demonstrate how administrative district boundaries improve cost accuracy in future phases without altering current evaluations.

---

## 1. Why Localized Benchmarking is Needed

In the Members of Parliament Local Area Development Scheme (MPLADS), projects are physically executed, tendered, and supervised at the **District Level** under the authority of the **Implementing District Authority (IDA)** (District Magistrate / District Collector / Deputy Commissioner).

### Limitations of Statewide Benchmarking:
1. **Intra-State Geographic & Economic Divergence:**
   - In large states like Uttar Pradesh, district median costs vary by **120.14×**—from ₹19,199 in Rae Bareli and ₹20,900 in Jaunpur (micro solar light grants) to ₹14.86 Lakh in Agra and ₹23.07 Lakh in Mahrajganj.
   - Statewide pooling distorts baseline medians: an ordinary ₹10 Lakh community hall in Western UP is falsely flagged as a +380% cost anomaly against the state median, while an expensive work in Eastern UP may go unnoticed.
2. **PWD Schedule of Rates (SOR) Alignment:**
   - Official Schedule of Rates for materials, labor, and transportation are administered by District / State PWD offices, meaning fair market costs are locally clustered.
3. **Reduction of False Positives & Elimination of Masked Outliers:**
   - Across the 22,000 sanctioned works corpus, district-level benchmarking resolves **1,468 false positives** (works flagged statewide that are completely standard locally) and uncovers **410 hidden local outliers** (masked by high-cost districts elsewhere in the state).

---

## 2. Current MVP Methodology (Stage 2/3 Baseline)

- **Grouping Key:** `State + Work Category` (e.g., `Gujarat` + `Normal/Others`).
- **Sample Threshold:** Minimum peer sample size $N \ge 5$.
- **Statistic:** Median ($\tilde{x}$) of sanction amounts across all other works in the state cohort.
- **Formula:**
  $$\text{State Cost Deviation \%} = \frac{\text{Sanction Amount} - \text{State Peer Median}}{\text{State Peer Median}} \times 100$$
- **Role in System:** Directly feeds the Financial Risk Dimension (25% weight) and contributes to the overall 0–100 Priority Score.

---

## 3. Phase 2 Localized Methodology

- **Grouping Key:** `District + Work Category` (e.g., `VADODARA` + `Normal/Others`).
- **District Derivation:** Extracted deterministically from official `IDA` strings present in 100% of records.
- **Hierarchical Fallback:** If District cohort has $N < 5$, safely falls back to `State + Work Category`.
- **Target Work Exclusion:** The evaluated work is strictly excluded from its own peer cohort ($N_{\text{peers}} = N_{\text{cohort}} - 1$).
- **Role in System:** **Parallel demonstration only.** Rendered on the Work Detail page as an analytical comparator; does **NOT** alter the canonical Priority Score.

---

## 4. Exact Algorithm

```mermaid
flowchart TD
    A["Target Work (ID, State, IDA, Category, Sanction Amount X)"] --> B["Extract District from IDA<br/>(e.g., VADODARA)"]
    B --> C["Filter Sanctioned Works in (District, Category) with Amount > 0<br/>EXCLUDING Target Work"]
    C --> D{"District Peer Count<br/>N_dist >= 5?"}
    
    D -- "YES (98.02% of works)" --> E["peer_level = 'DISTRICT_CATEGORY'<br/>peer_median = median(district peers)<br/>comparable_works = N_dist"]
    
    D -- "NO (1.98% of works)" --> F["Filter Sanctioned Works in (State, Category) with Amount > 0<br/>EXCLUDING Target Work"]
    F --> G{"State Peer Count<br/>N_state >= 5?"}
    
    G -- "YES (1.77% of works)" --> H["peer_level = 'STATE_CATEGORY_FALLBACK'<br/>peer_median = median(state peers)<br/>comparable_works = N_state"]
    G -- "NO (0.20% of works)" --> I["peer_level = 'INSUFFICIENT_PEER_DATA'<br/>peer_median = null<br/>deviation = null"]
    
    E --> J["Calculate Local Cost Deviation:<br/>((Sanction Amount - peer_median) / peer_median) * 100"]
    H --> J
    I --> K["Render Neutral Data Gap Advisory"]
    J --> L["Render Localized Peer Benchmark Card"]
```

### Mathematical Formulation:
$$\text{Cost Deviation \%} = \frac{\text{Sanction Amount} - \tilde{x}_{\text{peer}}}{\tilde{x}_{\text{peer}}} \times 100$$
*(Sign is strictly preserved: $+1053.3\%$ indicates an amount $11.53\times$ the local median; $-20\%$ indicates $20\%$ below median).*

---

## 5. Demo Work 1: Vadodara Paver Block Work

Primary showcase work demonstrating that severe outliers remain outliers under both state and localized district scrutiny.

| Parameter | Value |
| :--- | :--- |
| **Canonical Work ID** | `WS/MP18058/2025-2026/161044` |
| **Project Description** | Paver block work at Atladra vahivati ward no. 11 BAPS chhatralay ane niramay aayurvedic hospital... |
| **State** | Gujarat |
| **IDA String** | `VADODARA(DISTRICT COLLECTOR VADODARA_IDA)` |
| **Derived Administrative District** | **VADODARA** |
| **Work Category** | `Normal/Others` |
| **Sanction Amount** | **₹49,46,073.00 (₹49.46 Lakh)** |
| **State Peer Cohort (Excl. Work)** | $N = 1,371$ peers \| Median = ₹2,98,985.00 (₹2.99 Lakh) |
| **Statewide Cost Deviation** | **+1,554.29%** |
| **District Peer Cohort (Excl. Work)** | $N = 58$ peers \| Median = ₹4,28,850.00 (₹4.29 Lakh) |
| **Localized Cost Deviation** | **+1,053.33%** |
| **Selected Benchmark Rule** | `DISTRICT_CATEGORY` |
| **Selection Reason** | District peer count ($N = 58$) exceeds minimum threshold of 5 peers. |
| **Priority Score Impact** | **Score remains exactly 79.00 (`SERIOUS PRIORITY`)** |

---

## 6. Demo Work 2: Alluri Sitharama Raju Street Light Work

Showcase work demonstrating **False Positive Reduction** (material shift in analytical interpretation).

| Parameter | Value |
| :--- | :--- |
| **Canonical Work ID** | `WS/MP18004/2024-2025/151986` |
| **Project Description** | Purchase of Street Lights |
| **State** | Andhra Pradesh |
| **IDA String** | `Alluri Sitharama Raju(DISTRICT COLLECTOR AND DISTRICT MAGISTRATE_IDA)` |
| **Derived Administrative District** | **Alluri Sitharama Raju** |
| **Work Category** | `Normal/Others` |
| **Sanction Amount** | **₹13,94,400.00 (₹13.94 Lakh)** |
| **State Peer Cohort (Excl. Work)** | $N = 806$ peers \| Median = ₹4,82,712.00 (₹4.83 Lakh) |
| **Statewide Cost Deviation** | **+188.87%** (*Flagged as high-cost outlier statewide*) |
| **District Peer Cohort (Excl. Work)** | $N = 16$ peers \| Median = ₹13,94,400.00 (₹13.94 Lakh) |
| **Localized Cost Deviation** | **+0.00%** (*Exactly matches local district median norm*) |
| **Selected Benchmark Rule** | `DISTRICT_CATEGORY` |
| **Selection Reason** | District peer count ($N = 16 \ge 5$). |
| **Interpretation Shift** | **Dramatic False Positive Resolution:** At the statewide level, the work appears +188.9% anomalous because rural/plain districts pull down the median. Within the hilly tribal district of Alluri Sitharama Raju, this tender is standard (0.00% deviation across 16 projects). |

---

## 7. State vs. District Comparison Summary Table

| Metric | Current MVP Benchmark | Phase 2 Localized Benchmark |
| :--- | :--- | :--- |
| **Geographic Unit** | Entire State / UT (34 entities) | Administrative District (669 entities) |
| **Total Cohorts** | 75 cohorts | 730 cohorts |
| **Eligible Sanctioned Works** | 22,000 works | 22,000 works |
| **Direct Peer Coverage ($N \ge 5$)** | 21,955 works (99.80%) | 21,565 works (98.02%) |
| **Fallback Required ($N < 5$)** | 45 works (0.20% unassessed) | 390 works (1.77% fall back to State) |
| **Total Coverage after Fallback** | 99.80% | **99.80%** (100% parity with baseline) |
| **System Status** | Active (Feeds Priority Score) | **Parallel Demonstration (Informational)** |
| **Priority Score Contribution** | Yes (25% financial weight) | No (Pure decision support) |

---

## 8. Limitations & Edge Cases Handled

1. **New or Small Districts with Low Data Density:**
   - In newly formed districts or small UTs with fewer than 5 sanctioned works in a category, the system automatically falls back to `State + Work Category` and displays a transparent warning banner.
2. **Multi-District Political Constituencies:**
   - By utilizing the `IDA` (statutory implementing authority) rather than `constituency`, the system cleanly aligns with PWD Schedule of Rates and avoids cross-district political distortions.
3. **No Unstructured Coordinates:**
   - Does not attempt artificial spatial clustering using noisy descriptions; relies exclusively on official government district registries.

---

## 9. Why No ML Model is Used for Localized Benchmarking

- **Institutional Explainability:** Government audit and financial oversight committees require explainable, defensible mathematical operations. A percentile/median calculation against an identifiable list of peer works can be audited and cross-examined in public records.
- **Separation of Concerns:** Machine learning is already effectively deployed in Stage 4A/4B via the **Dual-Cohort Isolation Forest** for high-dimensional spatial density anomalies. Peer cost benchmarking is intentionally deterministic to provide a grounded financial anchor.
- **Zero Hallucination or Drift:** A deterministic median requires no training parameters, hyperparameter tuning, or stochastic sampling.

---

## 10. Exact Presentation Script for Evaluation / Jury

> *"Respected Evaluators / Teachers,*
> 
> *In our current Stage 6 production system, financial cost deviations are benchmarked at the **State + Work Category** level across 26,081 works.*
> 
> *However, we recognized an important operational reality: India's Schedule of Rates and tender estimates are administered at the **District Level**, not across the entire state. A project in Gautam Buddha Nagar has very different cost structures from one in Jaunpur.*
> 
> *To address this, we developed a **Phase 2 Localized Peer Benchmarking Demonstration**.*
> 
> *As you can see on the screen for our primary demo work (`WS/MP18058/2025-2026/161044` in Vadodara, Gujarat):*
> - *Under the **State benchmark** (1,371 Gujarat peers), the median is ₹2.99 Lakh, showing a **+1,554% deviation**.*
> - *Under our new **Phase 2 District benchmark**, the system deterministically parsed the IDA to isolate 58 comparable works specifically within Vadodara District (Median: ₹4.29 Lakh).*
> - *Even against its local district peers, this paver block project remains a staggering **+1,053% cost outlier**, confirming that this anomaly is genuine and not an artifact of state-level aggregation.*
> 
> *Furthermore, as demonstrated in our second case study in Alluri Sitharama Raju district (`WS/MP18004/2024-2025/151986`), district-level benchmarking successfully eliminates false positives where statewide pooling falsely flags localized procurement packages.*
> 
> *Crucially, we implemented this as a **parallel demonstration** with a transparent fallback mechanism (98.02% district match, falling back to state when $N < 5$), ensuring our frozen baseline and canonical Priority Score remain 100% stable and verifiable."*
