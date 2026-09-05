"""Peer Benchmarking Service for MPLADS Sanctioned Works.

Implements statistical cohort benchmarking by (State, Work Category)
for sanction amounts with an explicit minimum cohort threshold (N >= 5).
"""

from typing import Dict, Any, Optional, Tuple
import pandas as pd
import numpy as np


class PeerBenchmarkService:
    """Calculates peer cost distributions and deviations for works."""

    def __init__(self, min_cohort_size: int = 5):
        self.min_cohort_size = min_cohort_size
        self.cohort_stats: Dict[Tuple[str, str], Dict[str, float]] = {}

    def fit(self, df_sanctioned: pd.DataFrame) -> "PeerBenchmarkService":
        """Compute distribution statistics for each (state, work_category) cohort.

        Requires df_sanctioned to contain:
        - state
        - work_category
        - sanction_amount
        """
        valid_df = df_sanctioned.dropna(subset=["state", "work_category", "sanction_amount"])
        valid_df = valid_df[valid_df["sanction_amount"] > 0]

        grouped = valid_df.groupby(["state", "work_category"])

        self.cohort_stats.clear()
        for (state, category), group in grouped:
            n = len(group)
            if n < self.min_cohort_size:
                continue

            amounts = group["sanction_amount"].values
            q1 = float(np.percentile(amounts, 25))
            median = float(np.median(amounts))
            q3 = float(np.percentile(amounts, 75))
            iqr = q3 - q1

            self.cohort_stats[(state, category)] = {
                "peer_count": n,
                "peer_q1": round(q1, 2),
                "peer_median": round(median, 2),
                "peer_q3": round(q3, 2),
                "peer_iqr": round(iqr, 2),
            }
        return self

    def benchmark_work(
        self, state: Optional[str], category: Optional[str], sanction_amount: Optional[float]
    ) -> Dict[str, Any]:
        """Compute peer metrics and cost deviation for a single work.

        Returns structured dictionary with:
        - peer_count
        - peer_q1
        - peer_median
        - peer_q3
        - peer_iqr
        - cost_deviation_percentage
        - cost_deviation_status
        """
        empty_res = {
            "peer_count": None,
            "peer_q1": None,
            "peer_median": None,
            "peer_q3": None,
            "peer_iqr": None,
            "cost_deviation_percentage": None,
            "cost_deviation_status": "INSUFFICIENT_PEERS",
        }

        if not state or not category or sanction_amount is None or sanction_amount <= 0:
            return empty_res

        stats = self.cohort_stats.get((state, category))
        if not stats:
            return empty_res

        median = stats["peer_median"]
        q1 = stats["peer_q1"]
        q3 = stats["peer_q3"]

        if median > 0:
            deviation_pct = round(((sanction_amount - median) / median) * 100, 2)
        else:
            deviation_pct = 0.0

        if sanction_amount < q1:
            status = "BELOW_PEER_RANGE"
        elif sanction_amount > q3:
            status = "ABOVE_PEER_RANGE"
        else:
            status = "WITHIN_PEER_RANGE"

        return {
            "peer_count": stats["peer_count"],
            "peer_q1": q1,
            "peer_median": median,
            "peer_q3": q3,
            "peer_iqr": stats["peer_iqr"],
            "cost_deviation_percentage": deviation_pct,
            "cost_deviation_status": status,
        }
