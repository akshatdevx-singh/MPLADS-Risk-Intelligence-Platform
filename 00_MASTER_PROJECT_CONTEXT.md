# MPLADS Risk Intelligence & Early Warning Platform
## Master Project Context — ANTIGRAVITY KNOWLEDGE PACK

**Status:** Frozen project context for SIH 2026 prototype  
**Purpose:** This document is the first context file Antigravity should read.

---

## 1. Project identity

**Project name:** MPLADS Risk Intelligence & Early Warning Platform

**Problem Statement:** SIH26102 — Development of an AI-powered system to detect anomalies, fraud, and inefficiencies in MPLAD Scheme implementation.

**Positioning:**
> We are not replacing eSAKSHI. We are making eSAKSHI intelligent.

**One-line product description:**
> An explainable AI-powered intelligence layer over authorized MPLADS/eSAKSHI data that combines compliance, financial, operational, relationship and evidence signals to identify anomalies and potential fraud indicators, predict implementation risks, and recommend human action.

---

## 2. Core principle

The platform is an **intelligence and prioritization layer**, not an investigation or guilt-determination system.

Always distinguish:

- anomaly
- inefficiency
- compliance deviation
- data-quality issue
- potential fraud indicator
- confirmed fraud/criminal conduct

A single signal must NEVER be presented as proof of fraud.

The system detects, explains and prioritizes. Authorized humans review, verify, investigate and decide.

---

## 3. Frozen system flow

```text
Authorized MPLADS/eSAKSHI Data
            ↓
      Data Preprocessing
            ↓
     Feature Engineering
            ↓
 ┌──────────┼──────────┬───────────┐
 ↓          ↓          ↓           ↓
Compliance Financial  Relationship Evidence
 ↓          ↓          ↓           ↓
 └──────────┴──────────┴───────────┘
                    ↓
          Evidence Fusion Engine
                    ↓
             MPLADS Risk Profile
                    ↓
            Evidence Strength
                    ↓
             Data Coverage
                    ↓
           Predictive Early Warning
                    ↓
            Recommended Action
                    ↓
          Authorized Human Review
                    ↓
       Outcome / False-positive Feedback
```

---

## 4. Four intelligence layers

### A. Compliance & Monitoring Intelligence

Signals include:

- recommendation-to-sanction timeline
- sanction-to-completion timeline where available
- milestone/status sequencing
- payment/progress relationships where progress data exists
- missing/conflicting dates
- impossible values
- duplicates
- inconsistent status sequences
- stale/stalled implementation indicators

Rules must be parameterized from applicable MPLADS guidelines. Do not hardcode an unsupported legal deadline as an absolute rule.

### B. Financial & Operational Intelligence

Signals include:

- expenditure/payment versus sanctioned amount
- payment/utilisation patterns
- peer cost benchmarking
- abnormal expenditure patterns
- stalled implementation
- slow progress
- delayed milestones
- inefficient fund utilisation
- Isolation Forest as an additional unsupervised anomaly signal

Predictive categories are ONLY:

1. Delay Risk
2. Cost Escalation Risk
3. Compliance Slippage Risk

Do not predict an MP's criminal intent or fraud probability.

### C. Relationship & Behavioural Intelligence

Possible graph nodes:

- MP
- constituency
- district / IDA
- implementing agency
- vendor/contractor
- work
- payment
- location

Possible edges:

- recommended
- sanctioned
- executed-by
- paid-to
- located-in
- repeated relationship
- associated-with

MVP: NetworkX.

Future: GraphSAGE/GNN only after the MVP.

No hard dependency on bank accounts, PAN or other sensitive identifiers.

### D. Evidence Intelligence

Possible signals:

- evidence/photo availability
- stage-wise evidence completeness
- duplicate/reused image detection
- stage progression consistency
- document/evidence consistency
- location consistency only if metadata exists

Citizen verification is optional and NOT a core dependency.

---

## 5. Evidence Fusion

The fusion engine consumes:

- compliance signals
- financial signals
- operational signals
- relationship signals
- evidence signals
- optional citizen signals
- predictive ML signals

It produces:

### Risk Profile dimensions

| Dimension | Weight |
|---|---:|
| Financial | 25% |
| Compliance | 20% |
| Operational | 20% |
| Relationship | 15% |
| Evidence | 20% |

If a dimension is unavailable because the source does not contain the required data, the system must document the missing dimension and transparently renormalize the available weights.

### Three mandatory transparency indicators

**Overall Priority**  
Transparent weighted risk-priority score.

**Evidence Strength**  
Not the number of alerts. It considers signal count, independence and reliability.

**Data Coverage**  
How much relevant information was actually available for the work.

Missing data must NOT silently look like low risk.

---

## 6. Evidence-strength logic

Use a conservative hierarchy:

- one weak/unconfirmed signal → Observation
- two reasonably independent corroborating signals → Review
- multiple independent credible corroborating signals → High-priority verification

Do not turn correlation into proof.

---

## 7. Recommended action mapping

| Priority | Default action |
|---|---|
| Low | Monitor |
| Moderate | Request clarification |
| High | Prioritize field verification |
| Serious | Escalate for audit/further authorized action |

The recommendation is an operational suggestion, not an automated decision.

---

## 8. Human-in-the-loop

The system must always preserve:

```text
AI detects
AI explains
AI prioritizes
AI predicts implementation risk
        ↓
Human reviews
Human verifies
Human investigates
Human decides
```

False-positive workflow:

```text
Risk flag
  ↓
Authorized officer review
  ↓
Valid concern / False positive / Needs further investigation
  ↓
Outcome logged
  ↓
Feedback stored
  ↓
Future recalibration
```

---

## 9. Data strategy

Primary prototype data should use the **official public MPLADS/eSAKSHI CSV exports supplied to this project**.

Do NOT replace the real public data with a synthetic-only dataset.

Use controlled synthetic/demo augmentation ONLY where the public data does not expose a needed field or where a planted test case is required.

Never present synthetic values as official government data.

The UI should distinguish:

- Official Public Data
- Derived Feature
- Controlled Demonstration Data

---

## 10. Current supplied official CSVs

The current project data package contains:

1. Works Sanctioned.csv
2. Expenditure on Completed and On-going Works as on Date.csv
3. Works Completed.csv
4. Allocated Limit for Honble MPs.csv
5. Amount consented for Calamity.csv

These files are raw source data and must be preserved unchanged.

---

## 11. Current known data schema

### Works Sanctioned.csv

22,001 rows, 12 columns:

- Sr. No.
- Work category
- Work
- State
- IDA
- Hon'ble Members of Parliament
- Constituency
- Work description
- Recommended date
- Sanction Date
- Sanction Amount ( ₹ )
- Work Status

The `Work` field contains a work identifier plus a textual work title/description. Example pattern:

`WS/MP620/2024-2025/133166-...`

### Expenditure on Completed and On-going Works as on Date.csv

6,001 rows, 11 columns:

- Sr. No.
- State
- Work
- Work ID
- IDA
- Hon'ble Members of Parliament
- Constituency
- Expenditure Date
- Vendor Name
- Payment Status
- Fund Disbursed Amount ( ₹ )

### Works Completed.csv

3,001 rows, 11 columns:

- Sr. No.
- Work Category
- Work
- State
- IDA
- Work Description
- Hon'ble Members of Parliament
- Constituency
- Image
- Completion Date
- Amount Disbursed ( ₹ )

### Allocated Limit for Honble MPs.csv

544 rows, 5 columns:

- Sr. No.
- State
- Hon'ble Members of Parliaments
- Constituency
- Allocated AMOUNT ( ₹ )

### Amount consented for Calamity.csv

13 rows, 6 columns:

- Sr. No.
- Calamity Type
- Calamity Name
- Hon'ble Members of Parliament
- Date of Consent
- Consent Amount ( ₹ )

---

## 12. Important real-data integration findings

The current supplied data has useful overlaps:

- Sanctioned ↔ Expenditure can be joined using normalized Work ID.
- Sanctioned ↔ Completed can be joined using normalized Work ID extracted from the Work field.
- Expenditure contains Vendor Name and can support relationship analysis.
- Completed contains an Image field, but the CSV does not itself guarantee that an actual downloadable image is available.
- Physical progress percentage is NOT directly available in the supplied public CSVs.

Therefore do NOT fabricate physical-progress percentages as if they came from eSAKSHI.

---

## 13. What the MVP should demonstrate

A judge should be able to:

1. Open a risk-ranked list of works.
2. Select a work.
3. See its risk dimensions.
4. See why it was flagged.
5. See financial/timeline/relationship/evidence signals.
6. See Evidence Strength.
7. See Data Coverage.
8. See Delay/Cost/Compliance early-warning categories.
9. See a recommended human action.
10. Record a review outcome.

---

## 14. Absolute prohibitions

Do NOT build the prototype around:

- accusations of corruption
- fraud probability presented as fact
- criminal-intent prediction
- bank/PAN scraping
- bypassing authentication
- bypassing rate limits
- unauthorized eSAKSHI access
- invented government data
- fake accuracy percentages
- fake fraud-detection claims
- automated punitive decisions
- mandatory citizen accounts/OTP
- unnecessary chatbot functionality

---

## 15. Prototype success criterion

The prototype succeeds if it makes this question easy to answer:

> **Which MPLADS work needs attention first, why, what evidence supports that concern, how strong is the evidence, how complete is the data, and what should an authorized officer do next?**
