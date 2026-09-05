"""Localized Peer Benchmarking Service (Phase 2 Demonstration).

Implements hierarchical administrative district-level peer benchmarking:
1. Derives administrative District deterministically from IDA.
2. Cohort: District + Work Category.
3. Excludes target work from its own peer statistics.
4. Requires N >= 5.
5. If N < 5, falls back to State + Work Category.
6. If both < 5, returns INSUFFICIENT_PEER_DATA.

NOTE: This is a parallel Phase 2 demonstration analytical feature.
It does NOT alter frozen Stage 1-6 datasets, Isolation Forest models,
risk dimensions, or the canonical Priority Score.
"""

from typing import Dict, Any, Optional, List, Tuple
import re
import pandas as pd
import numpy as np


def extract_district_from_ida(ida_str: Optional[str]) -> str:
    """Extracts administrative district name from official IDA string.
    
    Format: 'Ahmedabad(DISTRICT COLLECTOR AHMADABAD_IDA)' -> 'Ahmedabad'
    """
    if not ida_str or pd.isna(ida_str):
        return "UNKNOWN"
    s = str(ida_str).strip()
    m = re.match(r"^([^\(]+)\(", s)
    if m:
        return m.group(1).strip()
    return s


class LocalizedBenchmarkService:
    """Deterministic, transparent local peer benchmarking engine."""

    def __init__(self, min_cohort_size: int = 5):
        self.min_cohort_size = min_cohort_size
        self.is_ready = False
        self._works_by_id: Dict[str, Dict[str, Any]] = {}
        # Precomputed lists of (work_id, sanction_amount) grouped by keys
        self._district_cat_cohorts: Dict[Tuple[str, str], List[Tuple[str, float]]] = {}
        self._state_cat_cohorts: Dict[Tuple[str, str], List[Tuple[str, float]]] = {}

    def fit_from_dataframe(self, df: pd.DataFrame) -> "LocalizedBenchmarkService":
        """Builds index from works master dataframe."""
        self._works_by_id.clear()
        self._district_cat_cohorts.clear()
        self._state_cat_cohorts.clear()

        # Only works with positive sanction amounts are eligible for peer cost benchmarking
        sanc_df = df.dropna(subset=["canonical_work_id", "state", "work_category", "sanction_amount"]).copy()
        sanc_df = sanc_df[sanc_df["sanction_amount"] > 0]

        for _, r in df.iterrows():
            cwid = str(r["canonical_work_id"])
            ida = str(r.get("ida", "")) if pd.notna(r.get("ida")) else ""
            dist = extract_district_from_ida(ida)
            amt = float(r["sanction_amount"]) if pd.notna(r.get("sanction_amount")) and float(r["sanction_amount"]) > 0 else None
            
            self._works_by_id[cwid] = {
                "work_id": cwid,
                "state": str(r.get("state", "")),
                "ida": ida,
                "district": dist,
                "work_category": str(r.get("work_category", "")),
                "sanction_amount": amt,
            }

        # Build cohort index for fast lookup
        for _, r in sanc_df.iterrows():
            cwid = str(r["canonical_work_id"])
            st = str(r["state"])
            cat = str(r["work_category"])
            ida = str(r.get("ida", "")) if pd.notna(r.get("ida")) else ""
            dist = extract_district_from_ida(ida)
            amt = float(r["sanction_amount"])

            # District + Category
            d_key = (dist, cat)
            if d_key not in self._district_cat_cohorts:
                self._district_cat_cohorts[d_key] = []
            self._district_cat_cohorts[d_key].append((cwid, amt))

            # State + Category
            s_key = (st, cat)
            if s_key not in self._state_cat_cohorts:
                self._state_cat_cohorts[s_key] = []
            self._state_cat_cohorts[s_key].append((cwid, amt))

        self.is_ready = True
        return self

    def calculate_work_benchmark(self, work_id: str) -> Dict[str, Any]:
        """Calculates localized peer benchmark for a single work.
        
        Guarantees:
        1. Target work is strictly excluded from its own peer statistics.
        2. Uses robust MEDIAN.
        3. Enforces N >= 5.
        4. Fallback from District -> State -> Insufficient.
        """
        if not self.is_ready:
            raise RuntimeError("LocalizedBenchmarkService is not initialized")

        work = self._works_by_id.get(work_id)
        if not work:
            return self._empty_response(work_id, "WORK_NOT_FOUND")

        amt = work["sanction_amount"]
        st = work["state"]
        dist = work["district"]
        cat = work["work_category"]
        ida = work["ida"]

        if amt is None or amt <= 0 or not cat:
            return self._empty_response(work_id, "NO_VALID_SANCTION_AMOUNT", st, ida, dist, cat, amt)

        # 1. State cohort peers excluding target work
        s_key = (st, cat)
        s_pool = self._state_cat_cohorts.get(s_key, [])
        s_peer_amounts = [a for (wid, a) in s_pool if wid != work_id]
        s_count = len(s_peer_amounts)
        s_median = round(float(np.median(s_peer_amounts)), 2) if s_count >= self.min_cohort_size else None
        s_dev = round(((amt - s_median) / s_median) * 100, 2) if (s_median and s_median > 0) else None

        # 2. District cohort peers excluding target work
        d_key = (dist, cat)
        d_pool = self._district_cat_cohorts.get(d_key, [])
        d_peer_amounts = [a for (wid, a) in d_pool if wid != work_id]
        d_count = len(d_peer_amounts)

        # Decision rule
        if d_count >= self.min_cohort_size:
            d_median = round(float(np.median(d_peer_amounts)), 2)
            d_dev = round(((amt - d_median) / d_median) * 100, 2) if d_median > 0 else 0.0

            return {
                "work_id": work_id,
                "sanction_amount": amt,
                "state": st,
                "ida": ida,
                "district": dist,
                "work_category": cat,
                "peer_level": "DISTRICT_CATEGORY",
                "peer_area": dist,
                "comparable_works_count": d_count,
                "peer_median": d_median,
                "cost_deviation_percentage": d_dev,
                "state_peer_count": s_count,
                "state_peer_median": s_median,
                "state_cost_deviation_percentage": s_dev,
                "is_demo_feature": True,
                "disclaimer": "Phase 2 demonstration — does not change current Priority Score",
            }

        elif s_count >= self.min_cohort_size and s_median is not None:
            return {
                "work_id": work_id,
                "sanction_amount": amt,
                "state": st,
                "ida": ida,
                "district": dist,
                "work_category": cat,
                "peer_level": "STATE_CATEGORY_FALLBACK",
                "peer_area": f"{st} (Statewide Fallback)",
                "comparable_works_count": s_count,
                "peer_median": s_median,
                "cost_deviation_percentage": s_dev,
                "state_peer_count": s_count,
                "state_peer_median": s_median,
                "state_cost_deviation_percentage": s_dev,
                "is_demo_feature": True,
                "disclaimer": "Phase 2 demonstration — does not change current Priority Score",
            }

        else:
            return {
                "work_id": work_id,
                "sanction_amount": amt,
                "state": st,
                "ida": ida,
                "district": dist,
                "work_category": cat,
                "peer_level": "INSUFFICIENT_PEER_DATA",
                "peer_area": None,
                "comparable_works_count": d_count,
                "peer_median": None,
                "cost_deviation_percentage": None,
                "state_peer_count": s_count,
                "state_peer_median": None,
                "state_cost_deviation_percentage": None,
                "is_demo_feature": True,
                "disclaimer": "Phase 2 demonstration — does not change current Priority Score",
            }

    def _empty_response(
        self,
        work_id: str,
        reason: str,
        state: Optional[str] = None,
        ida: Optional[str] = None,
        district: Optional[str] = None,
        work_category: Optional[str] = None,
        sanction_amount: Optional[float] = None,
    ) -> Dict[str, Any]:
        return {
            "work_id": work_id,
            "sanction_amount": sanction_amount,
            "state": state,
            "ida": ida,
            "district": district,
            "work_category": work_category,
            "peer_level": "INSUFFICIENT_PEER_DATA",
            "peer_area": None,
            "comparable_works_count": 0,
            "peer_median": None,
            "cost_deviation_percentage": None,
            "state_peer_count": 0,
            "state_peer_median": None,
            "state_cost_deviation_percentage": None,
            "is_demo_feature": True,
            "disclaimer": "Phase 2 demonstration — does not change current Priority Score",
        }


# Singleton service instance
localized_benchmark_service = LocalizedBenchmarkService()
