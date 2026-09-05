# Architecture & Antigravity Build Rules

## 1. Recommended prototype stack

### Frontend

- React
- TypeScript
- Tailwind CSS
- Recharts or Plotly
- shadcn/ui if practical

### Backend

- Python
- FastAPI
- pandas
- NumPy
- scikit-learn
- NetworkX
- imagehash/OpenCV where needed

### Prototype storage

- SQLite

Future:

- PostgreSQL
- approved government infrastructure

---

## 2. Repository structure

Use this structure unless a technical reason requires a change:

```text
mplads-risk-intelligence/
├── README.md
├── docs/
│   ├── 00_MASTER_PROJECT_CONTEXT.md
│   ├── 01_REAL_DATA_CONTRACT.md
│   ├── 02_INTELLIGENCE_ENGINE_SPEC.md
│   ├── 03_ARCHITECTURE_AND_BUILD_RULES.md
│   ├── 04_UI_UX_SPEC.md
│   ├── 05_DEMO_TESTING.md
│   └── 06_ANTIGRAVITY_WORKFLOW.md
├── data/
│   ├── raw/
│   ├── processed/
│   ├── features/
│   └── demo_images/
├── backend/
│   ├── app/
│   ├── services/
│   ├── models/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
└── ml/
    ├── train.py
    ├── predict.py
    └── artifacts/
```

---

## 3. Build order

Antigravity MUST work incrementally.

### Phase 0
Inspect repository and CSV schemas.

Do not write major application code yet.

### Phase 1
Create ingestion and normalization.

### Phase 2
Create derived feature pipeline.

### Phase 3
Implement deterministic intelligence rules.

### Phase 4
Implement peer benchmarking.

### Phase 5
Implement Isolation Forest.

### Phase 6
Implement risk fusion.

### Phase 7
Implement FastAPI endpoints.

### Phase 8
Implement React dashboard.

### Phase 9
Implement NetworkX relationship view.

### Phase 10
Implement controlled evidence/image demo.

### Phase 11
Testing, error handling, UI polish and demo preparation.

---

## 4. Coding rules

- Do not rewrite the whole application for a small feature.
- Keep services modular.
- Use typed request/response schemas.
- Validate all input.
- Handle missing data explicitly.
- Never silently drop rows.
- Log preprocessing statistics.
- Keep raw data immutable.
- Avoid hardcoded example scores in production UI.
- Do not fake API responses once the real local API exists.
- Do not fabricate model accuracy.
- Add tests for each intelligence rule.
- Add a reproducible demo mode.

---

## 5. API principle

The frontend must consume backend-derived intelligence.

Do not duplicate risk calculations independently in React.

Suggested endpoints:

```text
GET /api/health
GET /api/overview
GET /api/works
GET /api/works/{work_id}
GET /api/works/{work_id}/signals
GET /api/works/{work_id}/relationships
GET /api/works/{work_id}/evidence
POST /api/works/{work_id}/review
GET /api/analytics/trends
```

---

## 6. Performance

The prototype should preprocess CSVs once rather than recalculating all features on every dashboard request.

Use:

```text
raw CSV
→ preprocessing
→ persisted processed dataset
→ feature computation
→ API
```

---

## 7. Security and ethics

Even though this is a hackathon prototype:

- treat public data responsibly
- never expose unnecessary sensitive fields
- no authentication bypass
- no scraping behind login
- no unauthorized APIs
- no personal data enrichment from unrelated sources
- no criminal allegations
- preserve human review

---

## 8. Scope control

Do NOT prioritize:

- chatbot
- mobile app
- complex authentication
- real-time government integration
- GNN
- PU learning
- advanced NLP
- automated enforcement

unless the core risk console is already working.

---

## 9. Definition of done

A phase is done only when:

- it runs
- it has sample output
- errors are handled
- basic tests exist
- the next phase can consume its output

Do not move to UI polish while the data pipeline is broken.
