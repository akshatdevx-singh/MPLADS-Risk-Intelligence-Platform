# UI/UX Specification — MPLADS Risk Intelligence

## 1. Design objective

The interface should look like a serious government/public-sector intelligence console:

- trustworthy
- restrained
- information-dense
- modern
- accessible
- explainable
- not flashy for the sake of being flashy

The Apple Design Skill may be used to improve interaction quality, hierarchy, spacing, motion and polish.

However:

> Apple-style aesthetics MUST NOT override the project's government/intelligence context, frozen information architecture, data transparency, or SIH requirements.

---

## 2. Primary navigation

Recommended:

```text
Overview
Works
Risk Intelligence
Relationships
Evidence
Analytics
Reviews
```

Keep navigation simple.

---

## 3. Overview dashboard

Show:

### KPI cards

- Total works
- Sanctioned amount
- Total disbursed
- Completed works
- High-priority works
- Data coverage

### Main visualizations

- risk distribution
- works by state
- work status distribution
- top risk categories
- timeline/financial trends

### Risk-ranked table

Columns:

```text
Priority
Work ID
State
Constituency
MP
Sanction Amount
Utilisation
Risk Score
Evidence Strength
Data Coverage
Recommended Action
```

---

## 4. Work detail page

This is the most important screen.

Header:

```text
Work ID
Work category
State
Constituency
Status
Overall Priority
```

Then:

### Risk Profile

Five dimension cards:

```text
Financial
Compliance
Operational
Relationship
Evidence
```

Show numeric score + short explanation.

### Why flagged?

Display individual signal cards:

```text
Signal
Severity
Observed value
Benchmark/threshold
Explanation
Source
```

### Financial section

Show:

- sanction amount
- total disbursed
- utilisation %
- peer median
- cost deviation
- expenditure timeline

### Compliance section

Show:

- recommended date
- sanction date
- sanction delay
- completion date if available
- status consistency

### Evidence section

Show:

- evidence available/missing
- image count if actual evidence exists
- duplicate detection result if implemented
- evidence strength

### Relationship section

Show:

```text
MP → Work → IDA → Vendor → Other Works
```

Use a clean interactive graph.

### Early warning

Only:

- Delay Risk
- Cost Escalation Risk
- Compliance Slippage Risk

### Recommended action

Example:

> Prioritize field verification

Then show why.

---

## 5. Trust layer

Every work detail should show:

```text
Data Coverage: 82%
Evidence Strength: Moderate

Data provenance:
✓ Official Public Data
✓ Derived Features
○ Controlled Demo Evidence
```

This prevents users from interpreting missing data as safety.

---

## 6. Review panel

Authorized reviewer can select:

```text
Valid concern
False positive
Needs further investigation
```

Optional note.

Show:

> AI recommendation is advisory. Final decision remains with authorized human officials.

---

## 7. Visual language

Use a government-compatible visual system:

- deep navy / dark blue text
- restrained red for warnings/high-priority
- neutral backgrounds
- strong whitespace
- accessible contrast
- compact tables
- clear typography

Do not use excessive gradients, neon colors or gaming-style dashboards.

---

## 8. Risk visualization

Avoid using red everywhere.

Use color only when semantic:

- neutral for normal
- amber for attention
- red for serious priority
- green for positive/completed states

Risk should also be communicated with text and icons, not color alone.

---

## 9. Motion

Use subtle transitions:

- page transitions
- card hover
- graph expansion
- filter changes

Avoid distracting animation.

---

## 10. Responsive behavior

Desktop is primary for the hackathon demo.

Still ensure reasonable tablet/mobile layout.

---

## 11. Demo-first UX

The first click should quickly answer:

> Which work needs attention first?

The second should answer:

> Why?

The third should answer:

> What should the officer do?

That is the core user journey.
