# MPLADS Risk Intelligence & Early Warning Platform

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-1.0.0-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB.svg)](https://reactjs.org/)
[![Vite](https://img.shields.io/badge/Vite-5.0-646CFF.svg)](https://vitejs.dev/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Isolation_Forest-F7931E.svg)](https://scikit-learn.org/)
[![Tests](https://img.shields.io/badge/Tests-196%20Passed-brightgreen.svg)]()

> *"We are not replacing eSAKSHI. We are making eSAKSHI intelligent."*

The **MPLADS Risk Intelligence & Early Warning Platform** is an institutional decision-support and audit triage system built for the Members of Parliament Local Area Development Scheme (MPLADS). It continuously analyzes official government transaction datasets across **26,081 canonical works** to detect multi-dimensional cost anomalies, timeline delays, post-sanction stagnation, and unusual expenditure cadences before public funds are exhausted.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    A["Official MoSPI Public CSVs<br/>(Sanctioned, Expenditure, Completed, Allocations)"] --> B["Ingestion, Cleaning & ID Normalization<br/>(26,081 Canonical Works)"]
    B --> C["Rule-Based Monitoring Engine<br/>(11 Institutional Compliance Signals)"]
    B --> D["Peer Cost Benchmarking Engine<br/>(State + Work Category | N >= 5)"]
    B --> E["Unsupervised Isolation Forest Models<br/>(Cohort A: Sanctioned | Cohort B: Expenditure)"]
    
    C --> F["Evidence Fusion Engine (Stage 5B)<br/>- Cross-family dependency discounting<br/>- Unassessed dimension transparency<br/>- Separation of Record Coverage vs Priority"]
    D --> F
    E --> F
    
    F --> G["5 Standardized Risk Dimensions<br/>(Financial, Compliance, Operational, Relationship, Evidence)"]
    G --> H["Priority Score (0-100) & Action Matrix<br/>(SERIOUS, HIGH, MODERATE, LOW)"]
    
    H --> I["FastAPI REST Backend Service<br/>(Port 8000 | Deterministic Pagination & Filtering)"]
    I --> J["React + Vite Portal UI<br/>(Port 5173 | Open-HIG Government Aesthetic)"]
```

---

## 🌟 Key Highlights

- **Overwhelming Focus on Ongoing Works:** Over **88.5% of records (23,081 works)** in the platform are ongoing projects in active lifecycle stages (`Physical Inspection`, `Vendor Identification`, `Sanction`, `Work partially Completed`).
- **100% Precision on Critical Projects:** Exactly **100% of works flagged for priority review (3,766 works: 331 Serious, 3,435 High)** belong to the ongoing works cohort.
- **Explainable Unsupervised ML:** Dual-cohort Isolation Forest models isolate mathematical outliers based on spatial feature density without requiring biased fraud labels.
- **Dependency-Aware Evidence Fusion:** Dynamic discounting (1.00× anchor, 0.50× corroborating) prevents double-counting related signals.
- **Human-in-the-Loop Safeguards:** Strictly avoids accusatory terminology; provides explainable signal provenance and actionable recommendations (`Data completion + targeted verification`, `Prioritize field verification`).

---

## 🚀 How to Clone & Run on Your PC (Quick Start Guide)

Follow these step-by-step instructions to run the entire platform on Windows, macOS, or Linux.

### Prerequisites

Make sure you have installed on your computer:
1. **Git:** [Download Git](https://git-scm.com/downloads)
2. **Python (version 3.10 or higher):** [Download Python](https://www.python.org/downloads/) *(On Windows, make sure to check "Add Python to PATH")*
3. **Node.js (version 18 or higher) and npm:** [Download Node.js](https://nodejs.org/)

---

### Step 1: Clone the Repository

Open your terminal (PowerShell, Command Prompt, or Bash) and clone the repository:

```bash
git clone https://github.com/akshatdevx-singh/MPLADS-Risk-Intelligence-Platform.git
cd MPLADS-Risk-Intelligence-Platform
```

---

### Step 2: Set Up Python Backend

In the project root directory, install the required Python packages:

```bash
pip install -r requirements.txt
```

Start the FastAPI backend server:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

You should see:
```text
[Main] Initializing RiskIntelligenceRepository...
[Main] RiskIntelligenceRepository ready with all Stage 1-5B artifacts.
INFO: Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

- **Backend URL:** `http://127.0.0.1:8000`
- **Health Check:** `http://127.0.0.1:8000/api/health`
- **Interactive Swagger API Documentation:** `http://127.0.0.1:8000/docs`

---

### Step 3: Set Up React Frontend

Open a **new, separate terminal window**, navigate to the `frontend` folder, and install dependencies:

```bash
cd frontend
npm install
```

Start the frontend development server:

```bash
npm run dev
```

You should see:
```text
  VITE v5.x.x  ready in 300 ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
```

Open your browser and navigate to: **`http://localhost:5173/`**

---

### Step 4: Run Automated Verification Tests

To verify that all algorithms, data integrity checks, and UI interactions are working with 100% fidelity:

#### Backend Test Suite (171 tests):
In the project root:
```bash
pytest backend/tests -v
```
*(All 171 tests pass in ~60 seconds)*

#### Frontend Test Suite (25 tests):
In the `frontend` directory:
```bash
cd frontend
npm test
```
*(All 25 tests pass in ~8 seconds)*

#### Production Build Check:
```bash
cd frontend
npm run build
```
*(Builds the production client bundle cleanly with zero TypeScript errors)*

---

## 🔍 Demonstration Guide (Step-by-Step Workflow)

### 1. Executive Dashboard (`/`)
- Open `http://localhost:5173/`.
- Review the **Executive KPIs** (`26,081 Works analysed`, `3,766 Priority review`, `2,647 AI observations`).
- Scroll to the **Ongoing Works Early Warning** card (`23,081 Ongoing Works`) and click **"View ongoing works →"**.

### 2. Ongoing Works Queue (`/works?source_completed=false`)
- Observe that the **[ Ongoing Works ]** preset button is highlighted.
- Note the active filter banner: *"Active Filter: Ongoing Works — Displaying active in-progress works across Sanction, Vendor Identification, and Physical Inspection stages. Completed works excluded."*
- Exactly **23,081 records** match this filter.

### 3. Deep-Dive Work Risk Profile (`/works/:id`)
- Click **"Inspect"** on the first project: **`WS/MP18058/2025-2026/161044`** (Paver block work in Vadodara, Gujarat):
  - **Lifecycle Status:** `Ongoing Work (In Progress)` | Physical Stage: `Physical Inspection`.
  - **Priority Score:** `79.00 / 100` (`SERIOUS`).
  - **Financial Dimension (99.0):** Sanctioned amount is ₹49.46 Lakh vs. Gujarat Peer Median ₹2.99 Lakh (**+1,554.25% cost deviation**).
  - **Compliance Dimension (70.0):** Recommendation-to-sanction delay of **228 days** (exceeds 90-day SLA).
  - **Operational Dimension (63.0):** Extended dormancy of **392 days** without physical or expenditure progress.
  - **Unsupervised AI Observation:** Isolation Forest flags the project in the **0.59th percentile** (bottom 0.6% outlier across 21,955 sanctioned works).
  - **Decision Support:** Recommends `Data completion + targeted verification` alongside institutional review actions.

---

## 📁 Repository Directory Structure

```text
MPLADS-Risk-Intelligence-Platform/
├── backend/                  # FastAPI REST API & analytical services
│   ├── api/routes.py         # Endpoints: health, dashboard, works, risk profile, signals
│   ├── services/             # Evidence fusion, monitoring engine, data repository
│   ├── models/               # Pydantic schemas and data transfer objects
│   └── tests/                # 171 automated unit and regression tests
├── data/
│   ├── raw/                  # Official public MoSPI CSV exports
│   ├── processed/            # Cleaned and normalized canonical datasets
│   └── features/             # Master feature tables, risk profiles, signals, dictionary
├── ml/                       # Machine learning pipeline
│   ├── isolation_forest.py   # Dual-cohort Isolation Forest models & feature transformers
│   ├── run_isolation_forest.py # Model execution and score emission pipeline
│   └── artifacts/            # Serialized models (.joblib) and training metadata
├── docs/
│   └── ONGOING_WORK_RISK_AUDIT.md # Authoritative technical audit report on ongoing works
├── frontend/                 # React 18 + Vite + Tailwind/Tokens frontend application
│   ├── src/components/       # Modular UI components (dashboard, works table, risk profile)
│   ├── src/pages/            # DashboardPage, WorkQueuePage, WorkDetailPage, AboutSchemePage
│   └── src/test/             # 25 Vitest unit and interaction tests
├── requirements.txt          # Python dependencies
└── README.md                 # Project documentation and setup guide
```

---

## 📜 Scheme Background & Regulatory Grounding

This platform is grounded in official guidelines issued by the **Ministry of Statistics and Programme Implementation (MoSPI)**, Government of India:
- **MPLADS Scheme Guidelines (2023 & revisions):** Framework governing recommendation, technical sanction, administrative sanction, and expenditure limits.
- **eSAKSHI Portal Integration:** Built to interface seamlessly with the digital end-to-end fund tracking architecture introduced under the revised scheme guidelines.
- **Viksit Bharat @ 2047 Alignment:** Fosters transparent, high-impact capital asset creation through data-driven governance.

---

## 👥 Authors & Acknowledgments

- Developed for the **Smart India Hackathon (SIH) 2026**.
- Built using official public datasets released by the Ministry of Statistics and Programme Implementation (MoSPI).
