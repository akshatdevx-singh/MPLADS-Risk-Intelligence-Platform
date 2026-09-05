# Antigravity Workflow — How to Build This Project

## IMPORTANT

Do not ask Antigravity to build the entire application in one prompt.

Give it the knowledge pack first.

Then use small implementation prompts.

---

# STAGE 0 — Knowledge loading

Give Antigravity these files first:

```text
00_MASTER_PROJECT_CONTEXT.md
01_REAL_DATA_CONTRACT.md
02_INTELLIGENCE_ENGINE_SPEC.md
03_ARCHITECTURE_AND_BUILD_RULES.md
04_UI_UX_SPEC.md
05_DEMO_AND_TESTING.md
06_ANTIGRAVITY_WORKFLOW.md
```

Also provide the five raw CSV files.

Also provide the user's Apple Design Skill if available.

### Instruction after uploading knowledge

Use this exact message:

> Read all project knowledge files and inspect all supplied CSV files. Do not write application code yet. First produce a concise implementation plan, confirm the actual CSV schemas, identify join keys, identify available versus unavailable intelligence fields, and list any assumptions. Treat the project knowledge files as the governing specification. Do not invent fields that are absent from the data. Wait for my next instruction before making code changes.

---

# STAGE 1 — Repository and data inspection

Prompt:

> Create only the project folder structure and data-inspection tooling. Place the supplied CSVs under data/raw without modifying them. Implement a data profiling script that reports row counts, columns, data types, missingness, duplicate rows, unique Work IDs, date parsing quality, amount parsing quality, and Work ID extraction success. Do not build the frontend yet. Do not invent data. Run the profiler and show me the results.

---

# STAGE 2 — Data pipeline

Prompt:

> Implement the canonical data pipeline according to 01_REAL_DATA_CONTRACT.md. Normalize Work IDs, parse dates and amounts, aggregate expenditure by Work ID, join sanctioned/expenditure/completed data where keys match, preserve source-presence flags, and write processed outputs. Add tests for joins and Work ID extraction. Do not implement risk scoring yet.

---

# STAGE 3 — Intelligence rules

Prompt:

> Implement the deterministic monitoring engine from 02_INTELLIGENCE_ENGINE_SPEC.md. Start with timeline, utilisation, expenditure activity, status/data-quality and peer-benchmark signals. Every signal must return structured evidence with category, severity, observed value, benchmark/threshold where applicable, explanation and provenance. Add unit tests. Do not create fake scores.

---

# STAGE 4 — ML

Prompt:

> Implement the Isolation Forest anomaly module using only genuinely available derived features. Train on the processed dataset, save the model artifact reproducibly, expose prediction functionality, and clearly label its output as an anomaly signal rather than fraud probability. Add tests and document the features used.

---

# STAGE 5 — Risk fusion

Prompt:

> Implement the Evidence Fusion Engine. Calculate Financial, Compliance, Operational, Relationship and Evidence dimensions using the frozen weights. Handle unavailable dimensions through documented renormalization. Produce Overall Priority, Evidence Strength and Data Coverage. Generate Delay Risk, Cost Escalation Risk and Compliance Slippage Risk only. Generate a recommended human action. Add tests for missing dimensions and explainability.

---

# STAGE 6 — Backend

Prompt:

> Build the FastAPI backend around the completed data and intelligence services. Create typed API schemas and endpoints for overview, works, work detail, signals, relationships, evidence, trends and human review. Do not duplicate intelligence calculations in the frontend. Add API tests.

---

# STAGE 7 — Frontend

Prompt:

> Build the React dashboard according to 04_UI_UX_SPEC.md. Prioritize the risk-ranked work table and work-detail risk console. Connect to the real FastAPI endpoints. Do not use hardcoded demo metrics when real processed data is available. Clearly display Data Coverage, Evidence Strength, data provenance and the human-review recommendation.

---

# STAGE 8 — Relationship graph

Prompt:

> Add the NetworkX relationship view using real relationships available in the expenditure/sanctioned data. Visualize MP, Work, IDA and Vendor relationships. Use neutral terminology such as repeated relationship. Do not label graph patterns as collusion or corruption.

---

# STAGE 9 — Evidence demo

Prompt:

> Add the evidence intelligence module. First support evidence availability from the real completed CSV. Then add a clearly separated controlled demonstration image folder for duplicate/reused-image detection using perceptual hashing. The UI must distinguish official public data from controlled demonstration evidence.

---

# STAGE 10 — Final hardening

Prompt:

> Audit the entire prototype against every requirement in the project knowledge files. Find broken assumptions, invented fields, misleading labels, fake metrics, missing-data problems, incorrect joins, UI inconsistencies and unsupported fraud claims. Fix only issues you identify. Run the complete test suite and produce a final demo checklist.

---

# STAGE 11 — Presentation readiness

Prompt:

> Prepare the application for a 3–5 minute SIH judge demonstration. Optimize the first-click journey: identify which work needs attention, explain why, show evidence strength/data coverage, show early warning categories, recommend human action, and record review outcome. Do not add unrelated features.

---

## Antigravity operating rules

At every stage:

1. Inspect before modifying.
2. Make small changes.
3. Run tests.
4. Show what changed.
5. Report assumptions.
6. Never invent unavailable data.
7. Never call anomaly = fraud.
8. Never fake accuracy.
9. Preserve raw data.
10. Do not move ahead to the next stage without confirming the current stage works.
