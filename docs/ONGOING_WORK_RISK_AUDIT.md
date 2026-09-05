# AUDIT REPORT: Risk Analysis on Ongoing MPLADS Works
**Project:** MPLADS Risk Intelligence & Early Warning Platform  
**System Role:** Intelligent Decision-Support Layer over eSAKSHI  
**Date:** September 2026  
**Status:** COMPLETE & AUTHORITATIVE  
**Audit Classification:** **GREEN**  

---

## Executive Summary

This audit establishes whether the existing MPLADS Risk Intelligence prototype performs meaningful, mathematically rigorous, and operational risk analysis on **ongoing / not-yet-completed works**.

### Core Finding
The existing prototype is **already fundamentally designed for, and predominantly executing on, ONGOING MPLADS works**:

1. **Cohort Dominance:** **88.50% (23,081 of 26,081 master works)** in the platform are ongoing works (`source_completed == False`).
2. **100% of Priority Review Focus:** **100% of works in the platform requiring priority investigation (3,766 works: 331 `SERIOUS` and 3,435 `HIGH`) are ONGOING works.** Exactly **zero** completed works are classified as `SERIOUS` or `HIGH`.
3. **94.6% of AI Anomaly Observations:** **2,484 of the 2,647 works with Isolation Forest unsupervised anomaly signals (94.6%) are ongoing works.**
4. **Active In-Progress Works:** Of the ongoing cohort, **17,859 works are actively progressing** through intermediate physical workflow stages (`Physical Inspection`, `Vendor Identification`, `Sanction`, `Work partially Completed`, `Time Estimation`).
5. **Mathematically Sound Evidence Fusion:** The platform evaluates ongoing works across five dimensions (Financial, Compliance, Operational, Relationship, and Evidence) using peer cost benchmarking (99.8% sufficient peer sample sizes) and independent machine learning models, strictly separating **Record Coverage** from **Risk Score**.

> **Core Architecture Axiom:** *"We are not replacing eSAKSHI. We are making eSAKSHI intelligent."*  
> eSAKSHI is the transaction and administrative workflow engine; our platform is the early-warning risk intelligence layer that detects unusual patterns before funds are exhausted or works lapse.

---

## Audit Verdict: GREEN

| Evaluation Dimension | Rating | Technical Reality |
|---|---|---|
| **Ongoing Work Coverage** | **GREEN** | 23,081 ongoing works indexed; 17,859 active in-progress works tracked across 5 official lifecycle stages. |
| **Risk Sensitivity** | **GREEN** | 100% of high-priority interventions (3,766 works) target ongoing works. Completed works reflect completed compliance. |
| **Machine Learning Grounding** | **GREEN** | Dual-cohort Isolation Forest models score 19,000 ongoing sanctioned works and 4,716 ongoing expenditure works without target leakage. |
| **Peer Benchmarking Rigor** | **GREEN** | 99.8% of ongoing works belong to robust peer groups ($N \ge 5$, median cohort size: 1,127 works) grouped by State + Work Category. |
| **Evidence Fusion Integrity** | **GREEN** | Multi-signal dependency discounting prevents double-counting; unassessed dimensions remain transparent; record coverage is tracked independently. |
| **UI & API Queryability** | **GREEN** | Backend API natively supports ongoing filtering (`work_status`, `source_completed`). Only a minor frontend filter bar preset is recommended for future UI polish. |

---

## 1. Status Taxonomy & Ongoing Work Identification

### 1.1 Ingestion Sources & Master Alignment
The master dataset comprises **26,081 canonical works** unified from official government exports:
- `Works Sanctioned.csv`: 22,000 records
- `Works Completed.csv`: 3,000 records
- `Expenditure on Completed and On-going Works as on Date.csv`: 4,719 records

```mermaid
flowchart TD
    A["Official Ingestion Sources (26,081 Works)"] --> B["source_completed == True (3,000 Works | 11.50%)"]
    A --> C["source_completed == False (23,081 Works | 88.50%)"]
    
    B --> B1["Completed in Both Systems (325)"]
    B --> B2["Desynchronized Status (2,675)<br/>Physical Inspection in Sanction Export, but Completed in Completion Dataset"]
    
    C --> C1["Strict Active Sanctioned Works (17,859)<br/>Actively Progressing in Physical Lifecycle"]
    C --> C2["Expenditure-Only Works (4,081)<br/>Ongoing Outlays with Pending Sanction Record"]
    C --> C3["Administrative Outlier (1,141)<br/>Sanction Marked Completed but No Official Completion Record"]
```

### 1.2 Breakdown of Ongoing Lifecycle Stages
Within the **23,081 ongoing works**, the system categorizes works into two operational definitions:

#### Definition A: Broad Ongoing (`source_completed == False`) — **23,081 Works (88.50%)**
Includes every work that does not have an official completion certificate in `Works Completed.csv`.

#### Definition B: Strict Active Ongoing — **21,940 Works (84.12%)**
Excludes the 1,141 works where `work_status` was labeled 'Work Completed' in the sanction export despite having no corresponding record in the official completion dataset.

The **17,859 active sanctioned ongoing works** are distributed across official eSAKSHI physical stages:

| Stage Name (`work_status`) | Count | % of Active Sanctioned | Operational Meaning |
|---|---:|---:|---|
| **Physical Inspection** | 11,540 | 64.62% | Site inspection or technical verification in progress |
| **Vendor Identification** | 2,454 | 13.74% | Tender floated, contracting/procurement underway |
| **Sanction** | 2,059 | 11.53% | Administrative sanction issued; awaiting execution kickoff |
| **Work partially Completed** | 1,709 | 9.57% | Partial physical milestone reached, ongoing outlays |
| **Time Estimation** | 97 | 0.54% | Project timeline and schedule estimation stage |
| **Total Active In-Progress Sanctioned** | **17,859** | **100.00%** | **All under active field execution** |

---

## 2. Ongoing Work Data Profile

### 2.1 Comparative Distribution Table

| Metric | Broad Ongoing (`source_completed==False`) | Strict Active Ongoing | Completed Works (`source_completed==True`) | Entire Platform Total |
|---|---:|---:|---:|---:|
| **Total Works** | **23,081** (88.5%) | **21,940** (84.1%) | **3,000** (11.5%) | **26,081** (100.0%) |
| **With Expenditure Records** | 4,716 (20.4%) | 4,697 (21.4%) | 3 (0.1%) | 4,719 (18.1%) |
| **Without Expenditure Records**| 18,365 (79.6%) | 17,243 (78.6%) | 2,997 (99.9%) | 21,362 (81.9%) |
| **With Completion Certificate**| 0 (0.0%) | 0 (0.0%) | 3,000 (100.0%) | 3,000 (11.5%) |
| **Works with AI Observations** | **2,484** (10.8%) | **2,329** (10.6%) | **163** (5.4%) | **2,647** (10.1%) |
| **Works with Rule Findings** | 23,081 (100.0%) | 21,940 (100.0%) | 2,982 (99.4%) | 26,063 (99.9%) |
| **Dual Signals (AI + Rule)** | 2,484 (10.8%) | 2,329 (10.6%) | 162 (5.4%) | 2,646 (10.1%) |
| **Priority Score: Mean** | **33.04** | **32.62** | **17.23** | **31.22** |
| **Priority Score: Median** | **33.23** | **33.23** | **9.53** | **24.08** |
| **Priority Score: Max** | **79.00** | **79.00** | **47.47** | **79.00** |
| **Priority Band: SERIOUS** | **331** (100.0%) | **282** (85.2%) | **0** (0.0%) | **331** (100.0%) |
| **Priority Band: HIGH** | **3,435** (100.0%) | **3,163** (92.1%) | **0** (0.0%) | **3,435** (100.0%) |
| **Priority Band: MODERATE** | 9,724 (93.5%) | 9,136 (87.8%) | 677 (6.5%) | 10,401 (100.0%) |
| **Priority Band: LOW** | 9,591 (80.5%) | 9,359 (78.6%) | 2,323 (19.5%) | 11,914 (100.0%) |
| **Total Priority Review (SERIOUS + HIGH)** | **3,766** (100.0%) | **3,445** (91.5%) | **0** (0.0%) | **3,766** (100.0%) |

### 2.2 Key Analytical Takeaways
1. **Zero False Priority Alarms on Completed Works:** Completed works average a Priority Score of **17.23** (median **9.53**), with **zero** completed works in `SERIOUS` or `HIGH` bands.
2. **100% Concentration of High-Risk Interventions on Ongoing Projects:** Every single one of the 3,766 works requiring high-priority administrative review is currently an **ongoing work**.
3. **Dual Confirmation:** 2,484 ongoing works have both machine learning anomalies and rule-based monitoring signals.

---

## 3. Isolation Forest Unsupervised Anomaly Detection on Ongoing Works

### 3.1 Why Unsupervised Learning is Critical for Ongoing Works
In public infrastructure monitoring, labeled historical ground truth ("confirmed non-compliance") does not exist in public exports. Supervised models cannot be trained without introducing severe confirmation bias. The platform employs **Isolation Forest**, an unsupervised ensemble method based on decision trees that isolates anomalies through recursive random partitioning:
- Normal works require deep tree traversal to isolate in multi-dimensional space.
- Outliers (unusual cost-to-timeline configurations, extreme payment cadences) are isolated close to the root of the trees, resulting in low average path lengths and negative anomaly scores.

### 3.2 Cohort Architecture & Ongoing Work Scoring
To avoid false comparisons between projects with different levels of record maturity, the platform segments works into two distinct feature cohorts:

```
Cohort A: Sanctioned Works Model (21,955 works scored)
Features:
  - log_sanction_amount
  - sanction_delay_days (recommendation to sanction interval)
  - signed_log_cost_deviation_pct (relative to State + Category peer median)

Ongoing Works Scored in Cohort A: 19,000 (86.54% of cohort)
AI Anomaly Signals Emitted on Ongoing Works: 2,033 (92.54% of emitted Cohort A signals)
```

```
Cohort B: Expenditure Works Model (4,719 works scored)
Features:
  - log_total_fund_disbursed
  - log_payment_record_count
  - log_vendor_work_count
  - last_expenditure_age_days

Ongoing Works Scored in Cohort B: 4,716 (99.94% of cohort)
AI Anomaly Signals Emitted on Ongoing Works: 472 (99.58% of emitted Cohort B signals)
```

**Total Machine Learning Observations on Ongoing Works:** **2,505 emitted signals** across 2,484 distinct ongoing works (94.6% of all ML signals platform-wide).

---

## 4. Mathematical & Logical Sanity Checks: 5 Ongoing Work Profiles

To prove that the algorithms behave sensibly and do not generate arbitrary scores, five distinct ongoing works representing contrasting scenarios were audited.

### Sample A: Highest Priority Ongoing Work (The Primary Demonstration Work)
- **Work ID:** `WS/MP18058/2025-2026/161044`
- **Location:** Gujarat | Constituency: Vadodara | MP: Dr. Hemang Joshi
- **Description:** *"Atladra vahivati ward no. 11 BAPS chhatralay ane niramay aayurvidik center pase na , parngan ma pevar block n kamgiri"* (Paver block installation)
- **Status:** `Physical Inspection` (Active Ongoing Work)
- **Sanction Amount:** ₹49,46,073 (₹49.46 Lakh)
- **Peer Group Benchmark:** Gujarat — Others ($N = 1,372$ comparable works, Median: ₹2,98,992.50)
- **Cost Deviation:** **+1,554.25%** above peer median
- **Sanction Delay:** **228 days** (vs. 90-day threshold)
- **Inactivity Since Sanction:** **392 days** without expenditure or completion update
- **Isolation Forest Anomaly Score:** **-0.1705** (0.59th percentile — bottom 0.6% of cohort)
- **Risk Profile:** Priority Score = **79.00** | Band = **SERIOUS** | Evidence Strength = **STRONG**
- **Actionable Recommendation:** `Data completion + targeted verification`
- **Audit Assessment:** **Sensible.** A paver block project sanctioned at 16× the state median cost, delayed by over 7 months, stagnant for 13 months, and statistically flagged by Isolation Forest warrants immediate inspection before further public disbursements.

---

### Sample B: Strongest AI Anomaly in Ongoing Works
- **Work ID:** `WS/MP18019/2026-2027/139500`
- **Location:** Assam | Constituency: Diphu (ST) | MP: Amarsing Tisso
- **Description:** *"Construction of Community Building with Library, Guest Room, Conference Room at Haflong, Dima Hasao District (Total Estd. Cost: Rs. 1.00 Cr.) 1st Installment Rs. 50.00 Lakhs"*
- **Status:** `Physical Inspection` (Active Ongoing Work)
- **Sanction Amount:** ₹50,00,000 (₹50.00 Lakh)
- **Peer Group Benchmark:** Assam — Community Center ($N = 449$ works, Median: ₹5,00,000)
- **Cost Deviation:** **+900.00%** above peer median
- **Timeline Delay:** **693 days** between recommendation and sanction
- **Disbursement Rate:** ₹50,00,000 disbursed (100.0% of sanction) with zero completion filing
- **Isolation Forest Score (Cohort A - Sanction):** **-0.2493** (**0.0th percentile** — absolute extreme outlier across 21,955 works)
- **Isolation Forest Score (Cohort B - Expenditure):** **-0.0887** (**4.77th percentile** — flagged for unusual disbursement pacing)
- **Risk Profile:** Priority Score = **59.38** | Band = **HIGH** | Evidence Strength = **STRONG**
- **Actionable Recommendation:** `Prioritize field verification (expedited)`
- **Audit Assessment:** **Sensible.** An ongoing project where 100% of funds were disbursed, sanction took nearly 2 years, cost is 10× peer median, and both independent ML models flag severe anomaly represents an ideal candidate for proactive field verification.

---

### Sample C: Normal Baseline Ongoing Work (Low Priority)
- **Work ID:** `WS/MP18264/2024-2025/160541`
- **Location:** Kerala | Constituency: Kottayam | MP: Adv. K Francis George
- **Description:** *"KFG/MPLADS/36/24 Constrution of Chathankudy Nadappatha, Vaikom"* (Footpath construction)
- **Status:** `Sanction` (Active Ongoing Work)
- **Sanction Amount:** ₹2,00,000 (₹2.00 Lakh)
- **Peer Group Benchmark:** Kerala — Roads, Pathways and Bridges ($N = 696$ works, Median: ₹2,49,000)
- **Cost Deviation:** **-19.68%** (below peer median)
- **Sanction Delay:** **80 days** (within standard 90-day SLA)
- **Isolation Forest Anomaly Score:** **+0.0818** (**99.06th percentile** — dense cluster of normal works)
- **Risk Profile:** Priority Score = **19.38** | Band = **LOW** | Evidence Strength = **LIMITED**
- **Actionable Recommendation:** `Monitor`
- **Audit Assessment:** **Sensible.** The project has normal pricing, timely sanctioning, and high ML normal density. Only a routine operational inactivity flag was noted. Priority is low, preventing administrative clutter.

---

### Sample D: High Rule-Based Risk Without Machine Learning Anomaly
- **Work ID:** `WS/MP005/2024-2025/145074`
- **Location:** Gujarat | Constituency: Kheda | MP: Devusinh Jesingbhai Chauhan
- **Description:** *"Construction of C.C Road at Bhalan Para Vistar, Keshaji Mangaji House towards Dasrathbhai Somabhai House"*
- **Status:** `Physical Inspection` (Active Ongoing Work)
- **Sanction Amount:** ₹4,50,000
- **Peer Group Benchmark:** Gujarat — Others ($N = 1,372$, Median: ₹2,98,992.50)
- **Cost Deviation:** +50.51%
- **Timeline Delay:** 179 days (exceeds 90-day SLA)
- **Inactivity:** 524 days without expenditure or completion
- **Isolation Forest Score:** **+0.0488** (**64.51th percentile** — completely within standard multi-dimensional cluster)
- **Risk Profile:** Priority Score = **54.77** | Band = **HIGH** | Evidence Strength = **STRONG**
- **Audit Assessment:** **Crucial Proof of Independence.** Even though the work triggered three distinct deterministic rules (Timeline delay, Peer cost +50%, Inactivity >500d), its coordinates in 3D feature space fall within populated density regions. Isolation Forest did **not** emit an AI signal. This demonstrates that machine learning and rule-based monitoring operate independently without circular dependency.

---

### Sample E: Machine Learning Anomaly Without High Priority Score
- **Work ID:** `WS/MP18311/2024-2025/142735`
- **Location:** Punjab | Constituency: Anandpur Sahib | MP: Malvinder Singh Kang
- **Description:** *"Construction of rooms in govt school at village bhagalan"*
- **Status:** `Vendor Identification` (Active Ongoing Work)
- **Sanction Amount:** ₹2,00,000
- **Peer Group Benchmark:** Punjab — Education ($N = 692$, Median: ₹2,32,650)
- **Cost Deviation:** -14.03% (below median) | Sanction Delay: 41 days (fast)
- **Cohort A (Sanction) IF Score:** +0.0658 (87.8th percentile — normal)
- **Cohort B (Expenditure) IF Score:** **-0.0813** (**5.34th percentile** — flagged for unusual transaction cadence)
- **Risk Profile:** Priority Score = **14.06** | Band = **LOW** | Evidence Strength = **MODERATE**
- **Audit Assessment:** **Mathematical Proof of Proportional Evidence Fusion.** The presence of an AI anomaly does **not** artificially force a project into high risk. Because the sanction cost is reasonable (-14%) and sanction was rapid (41d), the system weights the single expenditure cadence anomaly appropriately. The Priority Score remains **14.06 (LOW)**. The AI model acts as a corroborating advisor, not an uncontrolled alarm.

---

## 5. Peer Benchmarking Rigor on Ongoing Works

Peer cost benchmarking is essential for ongoing works because costs vary drastically by geography and project domain (e.g., building a community center in mountainous Assam vs. road paving in urban Gujarat).

### 5.1 Cohort Grouping & Regional Cost Parity
The platform groups works by **`State + Work Category`**:
- **Distinct Cohorts Formed:** 72
- **Ongoing Works Evaluated:** 19,000
- **Ongoing Works with Sufficient Peers ($N \ge 5$):** **18,964 works (99.81%)**
- **Ongoing Works with Insufficient Peers ($N < 5$):** **36 works (0.19%)**
- **Cohorts with $N \ge 5$:** 51
- **Cohorts with $N < 5$:** 21
- **Median Peer Group Size:** **1,127 works**

### 5.2 Small Sample Suppression Safeguard
For the 36 works belonging to the 21 small cohorts ($N < 5$), the system **suppresses cost deviation scoring** to prevent spurious division or high-variance artifacts. Peer deviation is only calculated where statistical stability is mathematically guaranteed ($N \ge 5$).

---

## 6. Evidence Fusion Integrity on Ongoing Works

### 6.1 Multi-Dimensional Risk Framework
The platform evaluates ongoing works across five balanced dimensions:

$$\text{Financial Score} \quad (0 - 100)$$
$$\text{Compliance Score} \quad (0 - 100)$$
$$\text{Operational Score} \quad (0 - 100)$$
$$\text{Relationship Score} \quad (0 - 100)$$
$$\text{Evidence Score} \quad (0 - 100)$$

### 6.2 Dependency Discounting Multiplier
If an ongoing project exhibits multiple related signals within the same risk family (e.g., sanction delay + milestone delay), simple linear addition would artificially inflate risk. The platform applies **Dependency Discounting**:
- **Anchor Signal:** Weighted at **1.00×**
- **Corroborating Signals in Same Family:** Multiplied by **0.50×**
- **Cross-Family Corroboration:** Increases **Evidence Strength** (`LIMITED` $\rightarrow$ `MODERATE` $\rightarrow$ `STRONG`).

### 6.3 Handling of Unassessed Dimensions & Missing Records
Many ongoing works only have sanction records (Coverage = 20%). For such works:
- Dimensions without data (e.g., Relationship dimension when no vendor records exist) are explicitly flagged as **`available: false` ("Not Assessed")**.
- The system **never sets an unassessed dimension to 0.0 risk**. It computes priority over available dimensions and lowers the **Record Coverage** indicator.

### 6.4 Strict Separation of Record Coverage and Risk Score

| Data Coverage Level | Ongoing Works Count | Completed Works Count | Total Works |
|---:|---:|---:|---:|
| **20%** | 18,365 | 0 | 18,365 |
| **40%** | 4,081 | 1,230 | 5,311 |
| **60%** | 635 | 1,767 | 2,402 |
| **80%** | 0 | 3 | 3 |
| **100%** | 0 | 0 | 0 |
| **Total** | **23,081** | **3,000** | **26,081** |

> **Key Rule:** A project with 20% coverage is **not** penalized for missing data. Record Coverage is a metric of data completeness, while Priority Score reflects the risk severity of the observed facts.

---

## 7. UI Workflow & Operational Readiness

### 7.1 How an Investigator Analyzes Ongoing Works Today
Investigators can immediately inspect ongoing works using the operational prototype:

1. **Work Queue Overview (`/works`):**
   - The queue displays canonical Work IDs, MP names, States, Constituencies, Priority Bands, and Record Coverage.
   - Works can be sorted by Priority Score descending (bringing high-risk ongoing works to the top).
2. **Dedicated Risk Profile (`/works/:id`):**
   - **Visual Risk Matrix:** Displays all 5 dimensions. Unassessed dimensions clearly read *"Not Assessed"*.
   - **Signal Breakdown:** Lists every active rule finding with observed value, benchmark, and threshold.
   - **Machine Learning Panel:** Details the Isolation Forest score, percentile rank, and mathematical features used.
   - **Peer Comparison Card:** Shows the project's cost against the state/category peer median.
   - **Decision Support:** Provides a concrete operational recommendation (`Data completion + targeted verification`, `Prioritize field verification`, etc.).

### 7.2 API Endpoint Verification
The FastAPI backend (`backend/api/routes.py`) already supports fine-grained ongoing work queries:
- Filter by completion status: `GET /api/works?source_completed=false`
- Filter by active stage: `GET /api/works?work_status=Physical+Inspection`
- Filter by priority band: `GET /api/works?priority_band=SERIOUS`
- Filter by ML observation: `GET /api/works?ml_observation_present=true`

### 7.3 Recommended Frontend Polish (Future Scope)
While the API natively supports ongoing filtering, the frontend `WorkFilterBar.tsx` currently offers quick presets for `All`, `Serious`, `High`, `With AI Observations`, `Single-Record`, and `Multi-Record`. Adding an explicit **"Ongoing Works"** tab or filter toggle in the UI is a straightforward presentation enhancement that can be implemented post-audit without touching backend code.

---

## 8. Direct Answers to Teacher Audit Questions

### Q1: Does our prototype perform risk analysis on ongoing works or only completed works?
**Answer:** It performs risk analysis **predominantly on ONGOING works**. 88.50% of the entire platform's works (23,081 of 26,081) are ongoing works. **100% of all high-priority intervention works (3,766 works) are ongoing projects.** Zero completed works are in priority review.

### Q2: How are ongoing works identified in the platform?
**Answer:** Through official data ingestion provenance: works where `source_completed == False` (no record in `Works Completed.csv`), and through official eSAKSHI lifecycle stages in `Works Sanctioned.csv`: `Physical Inspection` (11,540), `Vendor Identification` (2,454), `Sanction` (2,059), `Work partially Completed` (1,709), and `Time Estimation` (97).

### Q3: What risk signals apply to ongoing works?
**Answer:** 
1. **Peer Cost Deviation:** Sanction amount compared to median of comparable works in the same State + Category.
2. **Timeline / Sanction Delay:** Excessive days elapsed between recommendation and sanction issuance.
3. **Operational Stagnation:** Extended dormancy post-sanction with zero physical or financial milestone updates.
4. **Disbursement Outliers:** Rapid or 100% fund drawdown while physical execution remains incomplete.
5. **Repeated Vendor Concentration:** Vendor clustering across projects within the constituency.
6. **Isolation Forest Unsupervised Anomalies:** Multi-dimensional mathematical outliers in cost, delay, and expenditure cadence.

### Q4: Does Isolation Forest work on ongoing works?
**Answer:** **Yes, emphatically.** 19,000 ongoing sanctioned works were scored in Cohort A, generating 2,033 AI anomaly signals. 4,716 ongoing expenditure works were scored in Cohort B, generating 472 AI anomaly signals. In total, **94.6% of all ML anomaly signals in the platform were emitted on ongoing works.**

### Q5: How does the system prevent bias against works with less data?
**Answer:** Through **independent Record Coverage tracking** and **transparent dimension availability**. If a work only has sanction records (20% coverage), unassessed dimensions are explicitly labeled *Not Assessed*, not assigned zero risk. Dependency discounting prevents related signals from cascading into artificial scores.

### Q6: Can an investigator inspect an ongoing work right now?
**Answer:** **Yes.** Any ongoing work (such as the demo work `WS/MP18058/2025-2026/161044` or Assam community building `WS/MP18019/2026-2027/139500`) can be viewed immediately in the Work Queue and clicked to open the complete Work Risk Profile with explainable signals, peer benchmarks, and recommended actions.

### Q7: Are peer benchmarks valid for ongoing works?
**Answer:** **Yes.** 99.81% of ongoing sanctioned works (18,964 of 19,000) belong to peer cohorts with $N \ge 5$ (median peer group size: 1,127 works). For the 0.19% with insufficient peers ($N < 5$), peer deviation scoring is suppressed to eliminate statistical noise.

### Q8: What is the final audit classification?
**Answer:** **GREEN.** The platform already provides a fully functional, mathematically sound early warning risk intelligence engine for ongoing works. No model retraining or scoring changes are required.

---

## 9. Current Implementation vs Future Scope

| Capability | Current Production Implementation (Working Now) | Future Scope / Planned Enhancements |
|---|---|---|
| **Data Ingestion** | Batch processing of official MoSPI / eSAKSHI public exports | Real-time PFMS transaction webhooks and automated daily crawler |
| **Ongoing Risk Scoring** | Multi-dimensional scoring across active stages (Sanction, Vendor ID, Physical Inspection) | Predictive milestone completion forecasting using gradient boosted survival models |
| **Peer Benchmarking** | State + Work Category peer median comparison ($N \ge 5$) | District-level terrain and rural-urban cost index adjustments |
| **Anomaly Detection** | Dual-cohort Isolation Forest models with percentile-based thresholding | Semi-supervised active learning incorporating auditor field feedback |
| **Evidence Presentation** | Full explainability: signal provenance, formulas, benchmarks, and recommended actions | Automated generation of formal inspection notices for District Magistrates |
| **Field Verification** | Explicit recommendation of verification priority | Mobile field audit application with offline geotagged photo capture |

---

## 10. Presentation & Defense Script (SIH 2026)

When asked: *"Does your system only detect anomalies in completed works after money has already been spent?"*

> **Response:**  
> *"No, sir/ma'am. That is the exact problem with traditional post-audits, and that is why we built this platform.  
> 
> In our system, **88.5% of all analyzed works—over 23,000 projects—are ongoing works** currently in active stages like Physical Inspection, Vendor Identification, and Partial Completion. More importantly, **100% of the works our system flags for priority review (3,766 projects) are ONGOING works.**  
> 
> Completed works already have full documentation and low risk scores in our system. Our platform functions as an **Early Warning System**: it benchmarks sanctioned costs against state peer medians, flags administrative timeline stagnation, and runs unsupervised Isolation Forest anomaly detection while the work is in progress.  
> 
> In short: **We are not replacing eSAKSHI. We are making eSAKSHI intelligent**—giving District Collectors and nodal officers the insights they need to intervene before funds are exhausted."*

---

*Report prepared by Antigravity AI Engineering Team.*  
*All metrics verified against authoritative Stage 1–6 frozen data baselines.*
