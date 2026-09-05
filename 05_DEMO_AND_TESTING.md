# Demo & Testing Specification

## 1. Demo objective

Demonstrate functionality honestly using real public MPLADS data plus clearly labelled controlled demonstration data where necessary.

Do NOT claim that the prototype has proven real-world fraud detection accuracy.

Correct statement:

> Synthetic/controlled test cases validate system functionality and detection logic; real-world fraud detection accuracy requires validated historical investigation labels and production-scale evaluation.

---

## 2. Core demo story

### Step 1 — Overview

Show a risk-ranked list of works.

### Step 2 — Select a high-priority work

Show:

- Overall Priority
- five risk dimensions
- Evidence Strength
- Data Coverage

### Step 3 — Explain

Show 3–5 independent signals.

Example:

- elevated cost versus peer benchmark
- unusual timeline
- high utilisation without completion
- repeated vendor relationship
- missing evidence

### Step 4 — Early warning

Show:

```text
Delay Risk: HIGH
Cost Escalation Risk: MEDIUM
Compliance Slippage Risk: HIGH
```

### Step 5 — Recommendation

```text
Prioritize field verification
```

### Step 6 — Human review

Select:

```text
Needs further investigation
```

Add note.

---

## 3. Controlled anomaly cases

Create a separate controlled demo dataset or scenario layer.

Recommended cases:

### Case A — Timeline anomaly

Long recommendation-to-sanction interval.

### Case B — Financial anomaly

High sanction amount relative to comparable peers.

### Case C — Utilisation anomaly

High disbursement relative to sanction/completion state.

### Case D — Evidence anomaly

Missing or duplicated controlled demonstration images.

### Case E — Relationship observation

Vendor repeatedly associated with many works.

Do not call these fraud cases.

---

## 4. Unit tests

At minimum test:

### Data

- Work ID extraction
- date parsing
- amount parsing
- duplicate detection
- missing values

### Rules

- timeline calculation
- utilisation
- peer deviation
- stale activity
- status inconsistency

### Fusion

- weighted score
- missing-dimension renormalization
- priority band
- evidence strength
- data coverage

### API

- overview
- work list
- work detail
- review submission

---

## 5. Edge cases

Test:

- missing sanction amount
- zero sanction amount
- no expenditure records
- multiple expenditure records
- multiple vendors
- missing completion
- missing image
- malformed Work ID
- unmatched Work ID
- duplicate raw rows
- future dates
- negative amounts

The system should flag or handle these explicitly.

---

## 6. No fake accuracy

Never put:

```text
Accuracy 97%
Fraud Detection 94%
Precision 91%
```

unless there is a legitimate labelled evaluation dataset and reproducible calculation.

For the hackathon use:

```text
Controlled Test Cases Passed: X/Y
```

and explain the limitation.

---

## 7. Judge-facing transparency

Include a small methodology panel:

```text
Data:
Official public MPLADS/eSAKSHI exports

Intelligence:
Rules + peer benchmarking + Isolation Forest + relationship analysis + evidence signals

AI limitation:
Anomaly ≠ fraud

Decision:
Human-in-the-loop
```

---

## 8. Strong demo sentence

> “The platform does not accuse a work or person of fraud. It identifies explainable patterns that deserve attention, shows the supporting evidence and data coverage, and recommends the next human action.”
