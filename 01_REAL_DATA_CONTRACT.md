# Real Data Contract — MPLADS Public CSVs

## Purpose

This document defines how Antigravity must treat the supplied official public CSV exports.

---

## 1. Raw-data rule

Create:

```text
data/raw/
```

and place the five CSVs there.

NEVER modify raw files in place.

Create processed outputs under:

```text
data/processed/
```

and derived features under:

```text
data/features/
```

---

## 2. Required normalization

Create a robust Work ID normalization function.

The sanctioned/completed `Work` field may contain whitespace/tab artifacts and a work identifier followed by descriptive text.

The expenditure dataset already contains a dedicated `Work ID`.

The pipeline should:

1. trim whitespace
2. normalize tabs
3. normalize repeated spaces
4. extract the canonical `WS/MP.../.../...` identifier
5. uppercase identifiers
6. preserve the original raw value separately
7. report rows where extraction fails

Never silently discard unmatched records.

---

## 3. Canonical master work table

Create a `works_master` table/dataframe with one row per canonical Work ID.

Recommended fields:

```text
work_id
work_category
work_title
work_description
state
ida
mp_name
constituency
recommended_date
sanction_date
sanction_amount
work_status
completion_date
completion_amount_disbursed
total_fund_disbursed
vendor_count
vendor_names
evidence_image_available
source_sanctioned
source_expenditure
source_completed
```

Keep source-presence flags so missing source data is explicit.

---

## 4. Expenditure aggregation

Because one work can have multiple expenditure records, aggregate by Work ID:

```text
total_fund_disbursed = SUM(Fund Disbursed Amount)
payment_record_count = COUNT(records)
unique_vendor_count = COUNT(DISTINCT Vendor Name)
first_expenditure_date = MIN(Expenditure Date)
last_expenditure_date = MAX(Expenditure Date)
```

Do not assume every expenditure record is a separate work.

---

## 5. Derived financial features

Where sanctioned amount exists:

```text
utilisation_percentage =
    total_fund_disbursed / sanction_amount * 100
```

Guard against:

- zero sanction amount
- missing sanction amount
- duplicate joins
- negative/invalid values

Flag unusual values instead of silently clipping them.

---

## 6. Timeline features

Recommended:

```text
sanction_delay_days =
    sanction_date - recommended_date

completion_duration_days =
    completion_date - sanction_date
```

Do not label a value as legally non-compliant unless the applicable official rule is explicitly configured and sourced.

Use neutral labels such as:

- Timeline observation
- Delayed relative to configured benchmark
- Extended duration
- Missing date

---

## 7. Operational signals

Possible signals from currently available data:

- no expenditure record after sanction
- expenditure exists but work is not completed
- large utilisation without completion
- stale last expenditure date
- payment activity concentrated in a short period
- unusual payment pattern
- status/data inconsistency

These are monitoring signals, not proof of misconduct.

---

## 8. Peer benchmarking

Build configurable peer groups.

Possible dimensions:

- work category
- state
- constituency
- IDA
- similar textual work type
- sanction amount band

Start with robust statistics:

```text
peer_count
peer_median
peer_mean
peer_q1
peer_q3
```

Recommended deviation:

```text
cost_deviation_percentage =
    (sanction_amount - peer_median) / peer_median * 100
```

Only calculate when the peer group is sufficiently populated.

Display:

> Above peer benchmark

rather than:

> Overpriced / corrupt

unless the human user has additional evidence.

---

## 9. Vendor relationship signals

From expenditure data calculate:

```text
vendor_work_count
vendor_total_disbursed
vendor_distinct_constituencies
vendor_distinct_mps
vendor_distinct_idas
```

Potential UI label:

> Repeated vendor relationship

Do NOT label repeated relationships as collusion.

---

## 10. Evidence signals

The current completed CSV has an Image field.

Create:

```text
evidence_image_available = true/false
```

Do not claim the CSV provides a physical image if only a blank/missing field is present.

Actual duplicate-image detection may use a separate controlled image folder:

```text
data/demo_images/
```

with clear provenance:

> Controlled Demonstration Evidence

---

## 11. Data coverage

Compute coverage based on fields actually available for a work.

Example components:

- sanction data present
- expenditure data present
- completion data present
- timeline data present
- vendor data present
- evidence availability field present

The formula must be documented in code and UI.

Never make missing data increase confidence.

---

## 12. Data provenance UI

Every work-detail screen should show:

```text
Data provenance
Official Public Data: Yes
Derived features: Yes
Controlled demo evidence: No/Yes
```

This is a core trust feature.
