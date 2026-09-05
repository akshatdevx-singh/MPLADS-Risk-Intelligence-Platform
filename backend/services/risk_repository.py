"""In-Memory Repository and Query Engine for Stage 6 Risk Intelligence API.

This repository loads and indexes immutable artifacts once at startup:
- data/features/works_master.csv (26,081 works)
- data/features/monitoring_signals.csv (47,236 signals)
- data/features/ml_anomaly_signals.csv (2,668 signals)
- data/features/risk_profiles.csv (26,081 risk profiles)
- data/features/risk_profiles_detail.json (26,081 detailed risk explanation objects)
- data/features/risk_profile_summary.json (Executive dashboard aggregate statistics)

Read-only: Does NOT recalculate risk scores, duplicate formulas, or modify data.
"""

import os
import json
import math
from datetime import datetime, timezone
from collections import defaultdict
from typing import Dict, List, Optional, Any, Tuple
import pandas as pd
from fastapi import HTTPException
from backend.services.localized_benchmark import localized_benchmark_service


class RiskIntelligenceRepository:
    """Indexed in-memory data store for the MPLADS Risk Intelligence API."""

    def __init__(self, base_dir: Optional[str] = None):
        if base_dir is None:
            # Default to project root
            self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        else:
            self.base_dir = base_dir

        self.features_dir = os.path.join(self.base_dir, "data", "features")
        
        # State
        self.is_ready: bool = False
        self.load_error: Optional[str] = None
        self.artifact_stats: Dict[str, Dict[str, Any]] = {}

        # In-memory indexes
        self.master_by_id: Dict[str, Dict[str, Any]] = {}
        self.risk_by_id: Dict[str, Dict[str, Any]] = {}
        self.detail_by_id: Dict[str, Dict[str, Any]] = {}
        self.monitoring_signals_by_id: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.ml_signals_by_id: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self.summary_cache: Dict[str, Any] = {}
        self.unified_df: Optional[pd.DataFrame] = None

    def initialize(self) -> None:
        """Validates, loads, and indexes all Stage 1-5B artifacts."""
        try:
            self._validate_and_load_artifacts()
            self.is_ready = True
            self.load_error = None
        except Exception as exc:
            self.is_ready = False
            self.load_error = str(exc)
            # Log error clearly
            print(f"[RiskIntelligenceRepository] INITIALIZATION FAILED: {exc}")

    def _validate_and_load_artifacts(self) -> None:
        """Loads and validates each artifact strictly without creating empty fallbacks."""
        required_files = {
            "works_master": "works_master.csv",
            "monitoring_signals": "monitoring_signals.csv",
            "ml_anomaly_signals": "ml_anomaly_signals.csv",
            "risk_profiles": "risk_profiles.csv",
            "risk_profiles_detail": "risk_profiles_detail.json",
            "risk_profile_summary": "risk_profile_summary.json",
        }

        # Check file existence
        for name, filename in required_files.items():
            path = os.path.join(self.features_dir, filename)
            if not os.path.exists(path):
                raise FileNotFoundError(f"Required artifact '{filename}' missing at {path}")

        # 1. Load works_master.csv
        wm_path = os.path.join(self.features_dir, "works_master.csv")
        wm_df = pd.read_csv(wm_path)
        if len(wm_df) != 26081:
            raise ValueError(f"works_master.csv row count mismatch: expected 26,081, got {len(wm_df)}")
        self.artifact_stats["works_master.csv"] = {"available": True, "rows": len(wm_df)}
        
        # Fit Phase 2 localized peer benchmarking service (in-memory read-only)
        localized_benchmark_service.fit_from_dataframe(wm_df)

        # 2. Load monitoring_signals.csv
        ms_path = os.path.join(self.features_dir, "monitoring_signals.csv")
        ms_df = pd.read_csv(ms_path)
        if len(ms_df) != 47236:
            raise ValueError(f"monitoring_signals.csv row count mismatch: expected 47,236, got {len(ms_df)}")
        self.artifact_stats["monitoring_signals.csv"] = {"available": True, "rows": len(ms_df)}

        # 3. Load ml_anomaly_signals.csv
        ml_path = os.path.join(self.features_dir, "ml_anomaly_signals.csv")
        ml_df = pd.read_csv(ml_path)
        if len(ml_df) != 2668:
            raise ValueError(f"ml_anomaly_signals.csv row count mismatch: expected 2,668, got {len(ml_df)}")
        self.artifact_stats["ml_anomaly_signals.csv"] = {"available": True, "rows": len(ml_df)}

        # 4. Load risk_profiles.csv
        rp_path = os.path.join(self.features_dir, "risk_profiles.csv")
        rp_df = pd.read_csv(rp_path)
        if len(rp_df) != 26081:
            raise ValueError(f"risk_profiles.csv row count mismatch: expected 26,081, got {len(rp_df)}")
        self.artifact_stats["risk_profiles.csv"] = {"available": True, "rows": len(rp_df)}

        # 5. Load risk_profiles_detail.json
        dt_path = os.path.join(self.features_dir, "risk_profiles_detail.json")
        with open(dt_path, "r", encoding="utf-8") as f:
            self.detail_by_id = json.load(f)
        if len(self.detail_by_id) != 26081:
            raise ValueError(f"risk_profiles_detail.json count mismatch: expected 26,081, got {len(self.detail_by_id)}")
        self.artifact_stats["risk_profiles_detail.json"] = {"available": True, "keys": len(self.detail_by_id)}

        # 6. Load risk_profile_summary.json
        sm_path = os.path.join(self.features_dir, "risk_profile_summary.json")
        with open(sm_path, "r", encoding="utf-8") as f:
            self.summary_cache = json.load(f)
        self.artifact_stats["risk_profile_summary.json"] = {"available": True}

        # Build in-memory indexes
        for rec in wm_df.to_dict(orient="records"):
            wid = rec["canonical_work_id"]
            self.master_by_id[wid] = rec

        for rec in rp_df.to_dict(orient="records"):
            wid = rec["work_id"]
            self.risk_by_id[wid] = rec

        self.monitoring_signals_by_id = defaultdict(list)
        for rec in ms_df.to_dict(orient="records"):
            self.monitoring_signals_by_id[rec["work_id"]].append(rec)

        self.ml_signals_by_id = defaultdict(list)
        for rec in ml_df.to_dict(orient="records"):
            self.ml_signals_by_id[rec["work_id"]].append(rec)

        # Build unified dataframe for multi-field filtering and sorting
        # Join on canonical_work_id == work_id
        cols_from_wm = [
            "canonical_work_id", "work_category", "state", "ida", "mp_name",
            "constituency", "work_description", "work_status",
            "source_sanctioned", "source_expenditure", "source_completed"
        ]
        merged = pd.merge(
            rp_df,
            wm_df[cols_from_wm],
            left_on="work_id",
            right_on="canonical_work_id",
            how="inner"
        )
        self.unified_df = merged

    def ensure_ready(self) -> None:
        """Raises 503 if artifacts are not properly loaded."""
        if not self.is_ready:
            raise HTTPException(
                status_code=503,
                detail=f"Risk intelligence service unavailable: {self.load_error or 'Artifacts not loaded'}"
            )

    # ==========================================================================
    # QUERIES
    # ==========================================================================

    def get_health_status(self) -> Dict[str, Any]:
        """Returns service diagnostic status and row counts."""
        now_utc = datetime.now(timezone.utc).isoformat()
        if not self.is_ready:
            return {
                "status": "degraded",
                "timestamp": now_utc,
                "schema_version": "1.0.0",
                "artifacts": self.artifact_stats,
                "message": f"Service unavailable: {self.load_error}",
            }
        return {
            "status": "healthy",
            "timestamp": now_utc,
            "schema_version": "1.0.0",
            "artifacts": self.artifact_stats,
            "message": "All risk intelligence artifacts loaded and indexed successfully.",
        }

    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Returns aggregate dashboard summary from frozen summary artifact."""
        self.ensure_ready()
        return self.summary_cache

    def get_works(
        self,
        page: int = 1,
        page_size: int = 20,
        priority_band: Optional[str] = None,
        evidence_strength: Optional[str] = None,
        recommended_action: Optional[str] = None,
        minimum_priority: Optional[float] = None,
        maximum_priority: Optional[float] = None,
        state: Optional[str] = None,
        constituency: Optional[str] = None,
        mp_name: Optional[str] = None,
        work_status: Optional[str] = None,
        work_category: Optional[str] = None,
        source_sanctioned: Optional[bool] = None,
        source_expenditure: Optional[bool] = None,
        source_completed: Optional[bool] = None,
        ml_observation_present: Optional[bool] = None,
        minimum_coverage: Optional[float] = None,
        maximum_coverage: Optional[float] = None,
        search: Optional[str] = None,
        sort_by: str = "priority_desc",
    ) -> Dict[str, Any]:
        """Filters, sorts, and paginates works deterministically."""
        self.ensure_ready()
        df = self.unified_df

        # Apply deterministic filters (AND semantics)
        if priority_band is not None:
            df = df[df["priority_band"].str.upper() == priority_band.strip().upper()]

        if evidence_strength is not None:
            df = df[df["evidence_strength"].str.upper() == evidence_strength.strip().upper()]

        if recommended_action is not None:
            df = df[df["recommended_action"].str.strip() == recommended_action.strip()]

        if minimum_priority is not None:
            df = df[df["overall_priority"] >= minimum_priority]

        if maximum_priority is not None:
            df = df[df["overall_priority"] <= maximum_priority]

        if state is not None:
            df = df[df["state"].astype(str).str.contains(state.strip(), case=False, na=False)]

        if constituency is not None:
            df = df[df["constituency"].astype(str).str.contains(constituency.strip(), case=False, na=False)]

        if mp_name is not None:
            df = df[df["mp_name"].astype(str).str.contains(mp_name.strip(), case=False, na=False)]

        if work_status is not None:
            df = df[df["work_status"].astype(str).str.contains(work_status.strip(), case=False, na=False)]

        if work_category is not None:
            df = df[df["work_category"].astype(str).str.contains(work_category.strip(), case=False, na=False)]

        if source_sanctioned is not None:
            df = df[df["source_sanctioned"] == source_sanctioned]

        if source_expenditure is not None:
            df = df[df["source_expenditure"] == source_expenditure]

        if source_completed is not None:
            df = df[df["source_completed"] == source_completed]

        if ml_observation_present is not None:
            df = df[df["ml_observation_present"] == ml_observation_present]

        if minimum_coverage is not None:
            df = df[df["data_coverage_pct"] >= minimum_coverage]

        if maximum_coverage is not None:
            df = df[df["data_coverage_pct"] <= maximum_coverage]

        if search is not None and search.strip():
            q = search.strip()
            mask = (
                df["canonical_work_id"].astype(str).str.contains(q, case=False, na=False)
                | df["work_description"].astype(str).str.contains(q, case=False, na=False)
                | df["mp_name"].astype(str).str.contains(q, case=False, na=False)
                | df["constituency"].astype(str).str.contains(q, case=False, na=False)
                | df["state"].astype(str).str.contains(q, case=False, na=False)
            )
            df = df[mask]

        # Sorting with deterministic tie-breaker (canonical_work_id)
        if sort_by == "priority_asc":
            df = df.sort_values(by=["overall_priority", "canonical_work_id"], ascending=[True, True])
        elif sort_by == "evidence_strength_desc":
            strength_map = {"STRONG": 4, "MODERATE": 3, "LIMITED": 2, "NONE": 1}
            df = df.assign(_s_rank=df["evidence_strength"].map(strength_map).fillna(0))
            df = df.sort_values(by=["_s_rank", "overall_priority", "canonical_work_id"], ascending=[False, False, True])
        elif sort_by == "coverage_desc":
            df = df.sort_values(by=["data_coverage_pct", "canonical_work_id"], ascending=[False, True])
        elif sort_by == "coverage_asc":
            df = df.sort_values(by=["data_coverage_pct", "canonical_work_id"], ascending=[True, True])
        elif sort_by == "work_id_asc":
            df = df.sort_values(by=["canonical_work_id"], ascending=[True])
        else:
            # Default: priority_desc
            df = df.sort_values(by=["overall_priority", "canonical_work_id"], ascending=[False, True])

        total = len(df)
        total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 1
        page = max(1, min(page, total_pages)) if total > 0 else 1

        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_df = df.iloc[start_idx:end_idx]

        items = []
        for r in page_df.to_dict(orient="records"):
            items.append({
                "work_id": r["canonical_work_id"],
                "work_category": r.get("work_category"),
                "state": r.get("state"),
                "ida": r.get("ida"),
                "mp_name": r.get("mp_name"),
                "constituency": r.get("constituency"),
                "work_description": r.get("work_description"),
                "work_status": r.get("work_status"),
                "overall_priority": r.get("overall_priority") if pd.notna(r.get("overall_priority")) else None,
                "priority_band": r["priority_band"],
                "evidence_strength": r["evidence_strength"],
                "data_coverage_pct": float(r["data_coverage_pct"]),
                "financial_score": r.get("financial_score") if pd.notna(r.get("financial_score")) else None,
                "compliance_score": r.get("compliance_score") if pd.notna(r.get("compliance_score")) else None,
                "operational_score": r.get("operational_score") if pd.notna(r.get("operational_score")) else None,
                "relationship_score": r.get("relationship_score") if pd.notna(r.get("relationship_score")) else None,
                "evidence_score": r.get("evidence_score") if pd.notna(r.get("evidence_score")) else None,
                "recommended_action": r["recommended_action"],
                "active_family_count": int(r["active_family_count"]),
                "effective_independent_count": float(r["effective_independent_count"]),
                "total_signal_count": int(r["total_signal_count"]),
                "ml_observation_present": bool(r["ml_observation_present"]),
                "source_sanctioned": bool(r["source_sanctioned"]),
                "source_expenditure": bool(r["source_expenditure"]),
                "source_completed": bool(r["source_completed"]),
            })

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        }

    def get_work_risk(self, work_id: str) -> Dict[str, Any]:
        """Returns complete Stage 5B risk intelligence profile and explanation for a work."""
        self.ensure_ready()
        if work_id not in self.master_by_id:
            raise HTTPException(status_code=404, detail=f"Work with ID '{work_id}' not found")

        master_rec = self.master_by_id[work_id]
        risk_rec = self.risk_by_id.get(work_id)
        detail_rec = self.detail_by_id.get(work_id)

        if risk_rec is None or detail_rec is None:
            raise HTTPException(status_code=404, detail=f"Risk profile not found for work '{work_id}'")

        metadata = {
            "canonical_work_id": work_id,
            "work_category": master_rec.get("work_category"),
            "state": master_rec.get("state"),
            "ida": master_rec.get("ida"),
            "mp_name": master_rec.get("mp_name"),
            "constituency": master_rec.get("constituency"),
            "work_description": master_rec.get("work_description"),
            "work_status": master_rec.get("work_status"),
            "sanction_date": str(master_rec.get("sanction_date")) if pd.notna(master_rec.get("sanction_date")) else None,
            "sanction_amount": float(master_rec["sanction_amount"]) if pd.notna(master_rec.get("sanction_amount")) else None,
            "completion_date": str(master_rec.get("completion_date")) if pd.notna(master_rec.get("completion_date")) else None,
            "completed_amount": float(master_rec["completed_amount"]) if pd.notna(master_rec.get("completed_amount")) else None,
            "total_fund_disbursed": float(master_rec["total_fund_disbursed"]) if pd.notna(master_rec.get("total_fund_disbursed")) else None,
            "source_sanctioned": bool(master_rec.get("source_sanctioned")),
            "source_expenditure": bool(master_rec.get("source_expenditure")),
            "source_completed": bool(master_rec.get("source_completed")),
            "evidence_image_available": bool(master_rec.get("evidence_image_available")) if pd.notna(master_rec.get("evidence_image_available")) else False,
        }

        return {
            "work_id": work_id,
            "metadata": metadata,
            "overall_priority": risk_rec.get("overall_priority") if pd.notna(risk_rec.get("overall_priority")) else None,
            "priority_band": risk_rec["priority_band"],
            "evidence_strength": risk_rec["evidence_strength"],
            "data_coverage_pct": float(risk_rec["data_coverage_pct"]),
            "recommended_action": risk_rec["recommended_action"],
            "dimensions": detail_rec["dimensions"],
            "data_coverage_detail": detail_rec["data_coverage_detail"],
            "active_substantive_families": detail_rec["active_substantive_families"],
            "effective_independent_count": float(detail_rec["effective_independent_count"]),
            "total_signal_count": int(risk_rec["total_signal_count"]),
            "ml_observation_present": bool(risk_rec["ml_observation_present"]),
            "dependency_graph_components": detail_rec["dependency_graph_components"],
            "contributing_families": detail_rec["contributing_families"],
            "top_signals_summary": detail_rec.get("top_signals_summary", []),
            "localized_benchmark": localized_benchmark_service.calculate_work_benchmark(work_id),
        }

    def get_localized_benchmark(self, work_id: str) -> Dict[str, Any]:
        """Returns Phase 2 localized administrative district peer benchmark for a work."""
        self.ensure_ready()
        if work_id not in self.master_by_id:
            raise HTTPException(status_code=404, detail=f"Work with ID '{work_id}' not found")
        return localized_benchmark_service.calculate_work_benchmark(work_id)

    def get_work_signals(self, work_id: str) -> Dict[str, Any]:
        """Returns disaggregated Stage 3 and Stage 4B signals for a work."""
        self.ensure_ready()
        if work_id not in self.master_by_id:
            raise HTTPException(status_code=404, detail=f"Work with ID '{work_id}' not found")

        det_sigs = self.monitoring_signals_by_id.get(work_id, [])
        ml_sigs = self.ml_signals_by_id.get(work_id, [])

        deterministic_substantive = []
        informational = []
        data_gap = []
        ml_observations = []

        sev_counts = defaultdict(int)
        cat_counts = defaultdict(int)

        def clean_rec(s: Dict[str, Any]) -> Dict[str, Any]:
            src = s.get("source_fields")
            if isinstance(src, str):
                try:
                    src_list = json.loads(src.replace("'", '"'))
                except Exception:
                    src_list = [src]
            elif isinstance(src, list):
                src_list = src
            else:
                src_list = []

            obs_val = s.get("observed_value")
            if pd.isna(obs_val):
                obs_val = None

            return {
                "signal_id": s.get("signal_id", ""),
                "signal_type": s.get("signal_type", ""),
                "category": s.get("category", ""),
                "severity": s.get("severity", "INFO"),
                "observed_value": obs_val,
                "benchmark_value": s.get("benchmark_value") if pd.notna(s.get("benchmark_value")) else None,
                "threshold": s.get("threshold") if pd.notna(s.get("threshold")) else None,
                "explanation": s.get("explanation", ""),
                "source_fields": src_list,
                "provenance": s.get("provenance", ""),
            }

        for s in det_sigs:
            cleaned = clean_rec(s)
            sev = cleaned["severity"]
            cat = cleaned["category"]
            sev_counts[sev] += 1
            cat_counts[cat] += 1

            if cat == "Data-Gap" or "UNAVAILABLE" in cleaned["signal_type"] or "MISSING" in cleaned["signal_type"]:
                data_gap.append(cleaned)
            elif sev == "INFO":
                informational.append(cleaned)
            else:
                deterministic_substantive.append(cleaned)

        for s in ml_sigs:
            cleaned = clean_rec(s)
            sev = cleaned["severity"]
            cat = cleaned["category"]
            sev_counts[sev] += 1
            cat_counts[cat] += 1
            ml_observations.append(cleaned)

        total_sigs = len(det_sigs) + len(ml_sigs)

        return {
            "work_id": work_id,
            "total_signals": total_sigs,
            "deterministic_signals": deterministic_substantive,
            "ml_statistical_observations": ml_observations,
            "informational_observations": informational,
            "data_gap_signals": data_gap,
            "signal_counts_by_severity": dict(sev_counts),
            "signal_counts_by_category": dict(cat_counts),
        }

    def search_works(self, q: str, limit: int = 10) -> Dict[str, Any]:
        """Lightweight multi-field search for navigation and autocomplete."""
        self.ensure_ready()
        if not q or not q.strip():
            return {"query": q, "total_matches": 0, "limit": limit, "items": []}

        query = q.strip()
        df = self.unified_df
        mask = (
            df["canonical_work_id"].astype(str).str.contains(query, case=False, na=False)
            | df["work_description"].astype(str).str.contains(query, case=False, na=False)
            | df["mp_name"].astype(str).str.contains(query, case=False, na=False)
            | df["constituency"].astype(str).str.contains(query, case=False, na=False)
            | df["state"].astype(str).str.contains(query, case=False, na=False)
        )
        matched = df[mask].sort_values(by=["overall_priority", "canonical_work_id"], ascending=[False, True])

        total_matches = len(matched)
        limit = max(1, min(limit, 50))
        top_matched = matched.head(limit)

        items = []
        for r in top_matched.to_dict(orient="records"):
            items.append({
                "work_id": r["canonical_work_id"],
                "work_description": r.get("work_description"),
                "state": r.get("state"),
                "constituency": r.get("constituency"),
                "mp_name": r.get("mp_name"),
                "overall_priority": r.get("overall_priority") if pd.notna(r.get("overall_priority")) else None,
                "priority_band": r["priority_band"],
                "recommended_action": r["recommended_action"],
            })

        return {
            "query": query,
            "total_matches": total_matches,
            "limit": limit,
            "items": items,
        }


# Global repository instance
repository = RiskIntelligenceRepository()
