# Intelligence Engine Specification

## 1. Goal

Turn administrative data into transparent, explainable monitoring signals.

The engine is hybrid:

```text
Deterministic Rules
+
Statistical Benchmarking
+
Unsupervised ML
+
Relationship Analysis
+
Evidence Analysis
```

---

## 2. Rule-based signals

Implement first.

### Timeline

- recommendation → sanction delay
- sanction → completion duration
- missing date
- impossible date order

### Financial

- total disbursed vs sanction
- unusually high utilisation
- no expenditure after sanction
- expenditure without matching sanction
- unusual expenditure concentration

### Operational

- sanctioned but inactive
- expenditure ongoing but completion absent
- stale activity
- inconsistent status

### Data quality

- duplicates
- missing critical identifiers
- invalid amounts
- invalid dates
- impossible relationships

Each signal must return structured data:

```json
{
  "signal_id": "SANCTION_DELAY",
  "category": "COMPLIANCE",
  "severity": "MEDIUM",
  "value": 180,
  "threshold": 120,
  "explanation": "Sanction occurred 180 days after recommendation.",
  "source": "derived_from_official_public_data"
}
```

---

## 3. Isolation Forest

Use Isolation Forest as an additional anomaly signal.

Recommended feature candidates:

```text
sanction_amount
utilisation_percentage
payment_record_count
sanction_delay_days
completion_duration_days
cost_deviation_percentage
vendor_work_count
last_expenditure_age_days
```

Only use features that are genuinely available.

Preprocess numeric values appropriately.

Output:

```text
ml_anomaly
anomaly_score
model
```

Critical wording:

> ML anomaly score is an anomaly signal, NOT a fraud probability.

Do not train a supervised fraud classifier without genuine labelled fraud outcomes.

---

## 4. Risk dimensions

Calculate:

```text
Financial Risk
Compliance Risk
Operational Risk
Relationship Risk
Evidence Risk
```

Weights:

```text
Financial = 25%
Compliance = 20%
Operational = 20%
Relationship = 15%
Evidence = 20%
```

The score should be explainable from its contributing signals.

---

## 5. Missing-dimension handling

If a dimension cannot be computed because data is unavailable:

1. mark it unavailable
2. exclude its unavailable weight from the denominator
3. renormalize available weights
4. show Data Coverage
5. show which data was unavailable

Never treat missing information as zero risk.

---

## 6. Priority bands

Suggested default bands:

```text
0–29    LOW
30–49   MODERATE
50–69   HIGH
70–100  SERIOUS
```

These are prototype prioritization bands and should be configurable.

Do not call them government-defined risk categories.

---

## 7. Evidence Strength

Evidence Strength must be separate from Overall Priority.

Example conceptual model:

```text
Signal count
Signal independence
Signal reliability
Data coverage
```

A work with many duplicate variations of the same weak signal should NOT automatically get Strong evidence.

Suggested labels:

- Limited
- Moderate
- Strong

---

## 8. Predictive early warnings

Only these three categories:

### Delay Risk

Predict/estimate elevated likelihood of implementation delay based on timeline and activity patterns.

### Cost Escalation Risk

Identify patterns associated with elevated cost pressure using peer deviation and expenditure signals.

### Compliance Slippage Risk

Identify patterns suggesting process/timeline/data-quality slippage.

Do not output:

```text
Fraud probability: 87%
Corruption probability: 91%
MP intent: malicious
```

---

## 9. Recommended actions

```text
LOW       → Monitor
MODERATE  → Request clarification
HIGH      → Prioritize field verification
SERIOUS   → Escalate for audit/further authorized action
```

Always show the reasons.

---

## 10. Explainability

Every alert should answer:

1. What happened?
2. How unusual is it?
3. What source/derived field supports it?
4. Why does it affect the risk dimension?
5. What action is recommended?

For ML explanations, only claim feature importance/SHAP when actually implemented.

Do not fabricate SHAP values.

---

## 11. False-positive feedback

Store:

```text
review_outcome:
  valid_concern
  false_positive
  needs_further_investigation

review_note
reviewed_by
reviewed_at
```

For the prototype, this can be stored locally.

Future model recalibration can consume this feedback.
