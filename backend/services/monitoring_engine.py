"""Deterministic Monitoring and Anomaly Signal Engine for MPLADS.

Implements rule-based monitoring observations across Timeline, Financial,
Peer Cost, Operational, Status Synchronization, Evidence, Relationship,
and Data Quality dimensions without computing fraud probabilities or final risk scores.
"""

import os
import sys
import json
import logging
from collections import defaultdict
from datetime import datetime, date
from typing import Dict, Any, List, Optional, Set

import pandas as pd
import numpy as np

from backend.models.schemas import MonitoringSignal

logger = logging.getLogger(__name__)


class MonitoringEngine:
    """Deterministic monitoring engine generating structured observations."""

    def __init__(
        self,
        min_sanction_delay_days: int = 91,
        high_utilisation_threshold_pct: float = 90.0,
        completion_mismatch_threshold_pct: float = 5.0,
        min_peer_cost_deviation_pct: float = 25.0,
        stale_inactivity_threshold_days: int = 180,
        vendor_repeated_engagement_medium: int = 5,
        vendor_repeated_engagement_high: int = 10,
    ):
        self.min_sanction_delay_days = min_sanction_delay_days
        self.high_utilisation_threshold_pct = high_utilisation_threshold_pct
        self.completion_mismatch_threshold_pct = completion_mismatch_threshold_pct
        self.min_peer_cost_deviation_pct = min_peer_cost_deviation_pct
        self.stale_inactivity_threshold_days = stale_inactivity_threshold_days
        self.vendor_repeated_engagement_medium = vendor_repeated_engagement_medium
        self.vendor_repeated_engagement_high = vendor_repeated_engagement_high

    def evaluate_work(self, row: Dict[str, Any]) -> List[MonitoringSignal]:
        """Evaluate a single master work record and return all applicable monitoring signals."""
        signals: List[MonitoringSignal] = []
        seen_types: Set[str] = set()

        work_id = str(row.get("canonical_work_id") or "UNKNOWN_WORK")

        def add_signal(
            signal_type: str,
            category: str,
            severity: str,
            observed_value: Any,
            benchmark_value: Optional[Any],
            threshold: Optional[Any],
            explanation: str,
            source_fields: List[str],
            provenance: str,
        ):
            if signal_type in seen_types:
                return
            seen_types.add(signal_type)
            sig_id = f"{work_id}__{signal_type}"
            sig = MonitoringSignal(
                signal_id=sig_id,
                work_id=work_id,
                signal_type=signal_type,
                category=category,
                severity=severity,
                observed_value=observed_value,
                benchmark_value=benchmark_value,
                threshold=threshold,
                explanation=explanation,
                source_fields=source_fields,
                provenance=provenance,
            )
            signals.append(sig)

        # ----------------------------------------------------------------------
        # 1. TIMELINE SIGNALS
        # ----------------------------------------------------------------------
        rec_d_str = row.get("recommended_date")
        sanc_d_str = row.get("sanction_date")
        comp_d_str = row.get("completion_date")

        rec_d = self._parse_date(rec_d_str)
        sanc_d = self._parse_date(sanc_d_str)
        comp_d = self._parse_date(comp_d_str)

        # C. Invalid Timeline Check
        if sanc_d and rec_d and sanc_d < rec_d:
            add_signal(
                signal_type="INVALID_TIMELINE",
                category="DATA_QUALITY",
                severity="HIGH",
                observed_value=f"Sanction: {sanc_d_str}, Recommended: {rec_d_str}",
                benchmark_value=None,
                threshold="Sanction Date >= Recommended Date",
                explanation=f"Impossible chronology: Sanction date ({sanc_d_str}) is recorded prior to recommendation date ({rec_d_str}).",
                source_fields=["sanction_date", "recommended_date"],
                provenance="OFFICIAL_SOURCE",
            )
        elif comp_d and sanc_d and comp_d < sanc_d:
            add_signal(
                signal_type="INVALID_TIMELINE",
                category="DATA_QUALITY",
                severity="HIGH",
                observed_value=f"Completion: {comp_d_str}, Sanction: {sanc_d_str}",
                benchmark_value=None,
                threshold="Completion Date >= Sanction Date",
                explanation=f"Impossible chronology: Completion date ({comp_d_str}) is recorded prior to sanction date ({sanc_d_str}).",
                source_fields=["completion_date", "sanction_date"],
                provenance="OFFICIAL_SOURCE",
            )

        # Delay Days Evaluation
        delay_val = row.get("sanction_delay_days")
        if delay_val is not None and not pd.isna(delay_val):
            delay_days = int(delay_val)
            # B. Same-Day Sanction
            if delay_days == 0:
                add_signal(
                    signal_type="SAME_DAY_SANCTION_OBSERVATION",
                    category="TIMELINE",
                    severity="INFO",
                    observed_value=0,
                    benchmark_value=None,
                    threshold=0,
                    explanation="Recommendation and sanction dates are recorded on the same date.",
                    source_fields=["sanction_date", "recommended_date", "sanction_delay_days"],
                    provenance="DERIVED_FEATURE",
                )
            # A. Sanction Delay Observation
            elif delay_days >= self.min_sanction_delay_days:
                if delay_days > 365:
                    sev = "VERY_HIGH"
                elif delay_days > 180:
                    sev = "HIGH"
                else:
                    sev = "MEDIUM"
                add_signal(
                    signal_type="SANCTION_DELAY_OBSERVATION",
                    category="TIMELINE",
                    severity=sev,
                    observed_value=delay_days,
                    benchmark_value=90,
                    threshold=self.min_sanction_delay_days,
                    explanation=f"Sanction occurred {delay_days} days after recommendation (extended recommendation-to-sanction interval).",
                    source_fields=["sanction_date", "recommended_date", "sanction_delay_days"],
                    provenance="DERIVED_FEATURE",
                )

        # ----------------------------------------------------------------------
        # 2. FINANCIAL SIGNALS
        # ----------------------------------------------------------------------
        sanc_amt = self._to_float(row.get("sanction_amount"))
        disb_amt = self._to_float(row.get("total_fund_disbursed"))
        util_pct = self._to_float(row.get("utilisation_percentage"))

        if sanc_amt is not None and disb_amt is not None and sanc_amt > 0:
            # B. Over-Disbursement (>100%)
            if disb_amt > sanc_amt:
                pct_over = round(((disb_amt - sanc_amt) / sanc_amt) * 100, 2)
                sev = "HIGH" if pct_over > 10.0 else "MEDIUM"
                add_signal(
                    signal_type="OVER_DISBURSEMENT_OBSERVATION",
                    category="FINANCIAL",
                    severity=sev,
                    observed_value=round(disb_amt, 2),
                    benchmark_value=round(sanc_amt, 2),
                    threshold=100.0,
                    explanation=f"Recorded disbursement exceeds the sanctioned amount by {pct_over}% (₹{disb_amt:,.2f} vs ₹{sanc_amt:,.2f}).",
                    source_fields=["total_fund_disbursed", "sanction_amount"],
                    provenance="DERIVED_FEATURE",
                )
            # A. High Utilisation (>90% and <100%; exactly 100% is not an alert)
            elif util_pct is not None and self.high_utilisation_threshold_pct < util_pct < 100.0:
                add_signal(
                    signal_type="HIGH_UTILISATION",
                    category="FINANCIAL",
                    severity="MEDIUM",
                    observed_value=round(util_pct, 1),
                    benchmark_value=100.0,
                    threshold=self.high_utilisation_threshold_pct,
                    explanation=f"Recorded disbursement represents {util_pct:.1f}% of the sanctioned amount.",
                    source_fields=["total_fund_disbursed", "sanction_amount", "utilisation_percentage"],
                    provenance="DERIVED_FEATURE",
                )

        # C. Completion Amount Mismatch
        comp_amt = self._to_float(row.get("completed_amount"))
        if comp_amt is not None and sanc_amt is not None and sanc_amt > 0:
            diff_amt = comp_amt - sanc_amt
            pct_diff = round((diff_amt / sanc_amt) * 100, 2)
            abs_pct_diff = abs(pct_diff)
            if abs_pct_diff > self.completion_mismatch_threshold_pct:
                sev = "HIGH" if abs_pct_diff > 20.0 else "MEDIUM"
                direction = "exceeds" if diff_amt > 0 else "is lower than"
                add_signal(
                    signal_type="COMPLETION_AMOUNT_MISMATCH",
                    category="FINANCIAL",
                    severity=sev,
                    observed_value=round(comp_amt, 2),
                    benchmark_value=round(sanc_amt, 2),
                    threshold=self.completion_mismatch_threshold_pct,
                    explanation=f"Completed-record disbursement {direction} the sanctioned amount by {abs_pct_diff:.1f}% (₹{comp_amt:,.2f} vs ₹{sanc_amt:,.2f}).",
                    source_fields=["completed_amount", "sanction_amount", "completed_disbursement_difference"],
                    provenance="DERIVED_FEATURE",
                )

        # ----------------------------------------------------------------------
        # 3. PEER COST SIGNAL
        # ----------------------------------------------------------------------
        peer_cnt = self._to_float(row.get("peer_count"))
        peer_med = self._to_float(row.get("peer_median"))
        cost_dev = self._to_float(row.get("cost_deviation_percentage"))

        # Only evaluate if peer_count >= 5 and peer_median exists and cost_dev > threshold
        if peer_cnt is not None and peer_cnt >= 5 and peer_med is not None and peer_med > 0 and cost_dev is not None:
            if cost_dev >= self.min_peer_cost_deviation_pct:
                if cost_dev > 100.0:
                    sev = "VERY_HIGH"
                elif cost_dev > 50.0:
                    sev = "HIGH"
                else:
                    sev = "MEDIUM"
                add_signal(
                    signal_type="PEER_COST_DEVIATION",
                    category="PEER_COST",
                    severity=sev,
                    observed_value=round(cost_dev, 1),
                    benchmark_value=round(peer_med, 2),
                    threshold=self.min_peer_cost_deviation_pct,
                    explanation=f"Sanction amount is {cost_dev:.1f}% above the median of comparable works in the selected peer group.",
                    source_fields=["sanction_amount", "peer_median", "peer_count", "cost_deviation_percentage"],
                    provenance="DERIVED_FEATURE",
                )

        # ----------------------------------------------------------------------
        # 4. OPERATIONAL SIGNALS
        # ----------------------------------------------------------------------
        src_sanc = self._to_bool(row.get("source_sanctioned"))
        src_exp = self._to_bool(row.get("source_expenditure"))
        src_comp = self._to_bool(row.get("source_completed"))

        # A. Sanctioned without activity
        if src_sanc and not src_exp and not src_comp:
            stale_days = self._to_float(row.get("stale_sanction_inactivity_days"))
            if stale_days is not None and stale_days > self.stale_inactivity_threshold_days:
                sev = "HIGH" if stale_days > 365 else "MEDIUM"
                add_signal(
                    signal_type="SANCTIONED_WITHOUT_ACTIVITY",
                    category="OPERATIONAL",
                    severity=sev,
                    observed_value=int(stale_days),
                    benchmark_value=self.stale_inactivity_threshold_days,
                    threshold=self.stale_inactivity_threshold_days,
                    explanation=f"No expenditure or completion record is present in the supplied public export after {int(stale_days)} days since sanction.",
                    source_fields=["sanction_date", "source_expenditure", "source_completed", "stale_sanction_inactivity_days"],
                    provenance="DERIVED_FEATURE",
                )

        # B. Expenditure without completion
        if src_exp and not src_comp:
            pay_records = int(self._to_float(row.get("payment_record_count")) or 0)
            add_signal(
                signal_type="EXPENDITURE_WITHOUT_COMPLETION",
                category="OPERATIONAL",
                severity="LOW",
                observed_value=pay_records,
                benchmark_value=None,
                threshold=1,
                explanation="Expenditure records are present, but a completion record is not present in the supplied public export.",
                source_fields=["source_expenditure", "source_completed", "payment_record_count"],
                provenance="DERIVED_FEATURE",
            )

        # ----------------------------------------------------------------------
        # 5. STATUS SYNCHRONIZATION SIGNAL
        # ----------------------------------------------------------------------
        if src_comp and src_sanc:
            w_status = row.get("work_status")
            consistency_flag = row.get("status_consistency_flag")
            if consistency_flag == "COMPLIANCE_STATUS_DESYNCH" or (w_status and w_status != "Work Completed"):
                add_signal(
                    signal_type="STATUS_SYNC_OBSERVATION",
                    category="STATUS_SYNC",
                    severity="MEDIUM",
                    observed_value=w_status or "Unknown Status",
                    benchmark_value="Work Completed",
                    threshold="Workflow Status Consistency",
                    explanation=f"A completion record exists while the sanctioned-work export shows a different workflow status ('{w_status}'). This is a status synchronization observation requiring review.",
                    source_fields=["work_status", "status_consistency_flag", "source_completed"],
                    provenance="DERIVED_FEATURE",
                )

        # ----------------------------------------------------------------------
        # 6. EVIDENCE AVAILABILITY SIGNAL
        # ----------------------------------------------------------------------
        img_avail = row.get("evidence_image_available")
        # Only flag if completed and indicator is explicitly False / 'N/A'
        if src_comp:
            if img_avail is False or (isinstance(img_avail, str) and img_avail.lower() == "false"):
                add_signal(
                    signal_type="EVIDENCE_IMAGE_UNAVAILABLE",
                    category="EVIDENCE",
                    severity="LOW",
                    observed_value="N/A",
                    benchmark_value="Images",
                    threshold="Image Available Indicator",
                    explanation="No image availability indicator is present in the supplied completed-work export.",
                    source_fields=["evidence_image_available", "evidence_data_available"],
                    provenance="OFFICIAL_SOURCE",
                )

        # ----------------------------------------------------------------------
        # 7. VENDOR RELATIONSHIP SIGNAL
        # ----------------------------------------------------------------------
        v_work_cnt = self._to_float(row.get("vendor_work_count"))
        primary_vendor = row.get("primary_vendor_name")
        if v_work_cnt is not None and primary_vendor:
            v_cnt = int(v_work_cnt)
            if v_cnt >= self.vendor_repeated_engagement_medium:
                sev = "HIGH" if v_cnt >= self.vendor_repeated_engagement_high else "MEDIUM"
                add_signal(
                    signal_type="REPEATED_VENDOR_ENGAGEMENT",
                    category="RELATIONSHIP",
                    severity=sev,
                    observed_value=v_cnt,
                    benchmark_value=self.vendor_repeated_engagement_medium,
                    threshold=self.vendor_repeated_engagement_medium,
                    explanation=f"Vendor '{primary_vendor}' appears repeatedly across {v_cnt} works in the available expenditure data.",
                    source_fields=["primary_vendor_name", "vendor_work_count"],
                    provenance="DERIVED_FEATURE",
                )

        # ----------------------------------------------------------------------
        # 8. DATA QUALITY SIGNALS
        # ----------------------------------------------------------------------
        if not work_id or work_id.startswith("FAILED_"):
            add_signal(
                signal_type="MISSING_WORK_ID",
                category="DATA_QUALITY",
                severity="HIGH",
                observed_value=work_id,
                benchmark_value=None,
                threshold="Valid Canonical Work ID",
                explanation="Work identifier is malformed or unavailable in the supplied public export.",
                source_fields=["canonical_work_id"],
                provenance="OFFICIAL_SOURCE",
            )

        if src_sanc:
            if sanc_amt is None or pd.isna(sanc_amt):
                add_signal(
                    signal_type="MISSING_SANCTION_AMOUNT",
                    category="DATA_QUALITY",
                    severity="MEDIUM",
                    observed_value="Missing",
                    benchmark_value=None,
                    threshold="Sanction Amount > 0",
                    explanation="Sanction amount is unavailable in the supplied public export.",
                    source_fields=["sanction_amount"],
                    provenance="OFFICIAL_SOURCE",
                )
            elif sanc_amt <= 0:
                add_signal(
                    signal_type="INVALID_AMOUNT",
                    category="DATA_QUALITY",
                    severity="HIGH",
                    observed_value=sanc_amt,
                    benchmark_value=None,
                    threshold="Sanction Amount > 0",
                    explanation="Recorded sanction amount is zero or negative.",
                    source_fields=["sanction_amount"],
                    provenance="OFFICIAL_SOURCE",
                )

            if not sanc_d_str or not rec_d_str:
                add_signal(
                    signal_type="MISSING_REQUIRED_DATE",
                    category="DATA_QUALITY",
                    severity="LOW",
                    observed_value=f"Recommended: {rec_d_str or 'Missing'}, Sanction: {sanc_d_str or 'Missing'}",
                    benchmark_value=None,
                    threshold="Dates Present",
                    explanation="Key milestone date (recommendation or sanction date) is unavailable in the supplied public export.",
                    source_fields=["recommended_date", "sanction_date"],
                    provenance="OFFICIAL_SOURCE",
                )

            work_desc = row.get("work_description")
            if not work_desc or pd.isna(work_desc) or str(work_desc).strip() == "":
                add_signal(
                    signal_type="MISSING_DESCRIPTION",
                    category="DATA_QUALITY",
                    severity="LOW",
                    observed_value="Missing",
                    benchmark_value=None,
                    threshold="Work Description Non-empty",
                    explanation="Work description text is unavailable in the supplied public export.",
                    source_fields=["work_description"],
                    provenance="OFFICIAL_SOURCE",
                )

        return signals

    def evaluate_all(self, df_master: pd.DataFrame) -> List[MonitoringSignal]:
        """Evaluate all works in the master dataframe."""
        all_signals: List[MonitoringSignal] = []
        for _, row in df_master.iterrows():
            row_dict = row.to_dict()
            work_signals = self.evaluate_work(row_dict)
            all_signals.extend(work_signals)
        return all_signals

    def run_pipeline(self, master_csv_path: str, output_csv_path: str, profile_json_path: str):
        """Load works_master, generate monitoring signals, and save outputs."""
        if not os.path.exists(master_csv_path):
            raise FileNotFoundError(f"Master file not found: {master_csv_path}")

        df_master = pd.read_csv(master_csv_path)
        signals = self.evaluate_all(df_master)

        # Convert signals to DataFrame
        signal_dicts = [s.model_dump() for s in signals]
        df_signals = pd.DataFrame(signal_dicts)

        os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
        df_signals.to_csv(output_csv_path, index=False, encoding="utf-8")

        # Compile profiling metrics
        total_works = len(df_master)
        flagged_works = set(s.work_id for s in signals)
        works_with_signals = len(flagged_works)
        works_without_signals = total_works - works_with_signals

        cat_counts = dict(df_signals["category"].value_counts()) if len(df_signals) > 0 else {}
        sev_counts = dict(df_signals["severity"].value_counts()) if len(df_signals) > 0 else {}
        type_counts = dict(df_signals["signal_type"].value_counts()) if len(df_signals) > 0 else {}

        # Multiple independent signal categories
        work_to_cats = defaultdict(set)
        for s in signals:
            work_to_cats[s.work_id].add(s.category)

        multi_cat_works = sum(1 for cats in work_to_cats.values() if len(cats) > 1)

        profile = {
            "total_works_evaluated": total_works,
            "works_with_at_least_one_signal": works_with_signals,
            "works_with_zero_signals": works_without_signals,
            "total_signals_generated": len(signals),
            "works_with_multiple_independent_categories": multi_cat_works,
            "signals_by_category": cat_counts,
            "signals_by_severity": sev_counts,
            "signals_by_type": type_counts,
            "signals_output_file": output_csv_path,
        }

        with open(profile_json_path, "w", encoding="utf-8") as f:
            json.dump(profile, f, indent=2, default=str)

        return df_signals, profile

    @staticmethod
    def _parse_date(d_val: Any) -> Optional[date]:
        if not d_val or pd.isna(d_val) or not isinstance(d_val, str):
            return None
        try:
            return datetime.strptime(d_val.strip(), "%Y-%m-%d").date()
        except ValueError:
            return None

    @staticmethod
    def _to_float(val: Any) -> Optional[float]:
        if val is None or pd.isna(val) or val == "":
            return None
        try:
            return float(val)
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _to_bool(val: Any) -> bool:
        if val is None or pd.isna(val):
            return False
        if isinstance(val, bool):
            return val
        if isinstance(val, (int, float)):
            return val != 0
        return str(val).strip().lower() in ("true", "1", "yes")
