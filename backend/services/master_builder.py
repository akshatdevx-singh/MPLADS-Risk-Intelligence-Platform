"""Master Work Table and Derived Features Builder for MPLADS Platform.

Constructs the canonical works_master dataset (ONE ROW = ONE canonical_work_id)
joining Sanctioned, Expenditure, Completed, MP Allocation, and Calamity sources
with mathematically and administratively derived features.
"""

import os
import re
import json
import logging
from datetime import date, datetime
from collections import defaultdict
from typing import Dict, Any, List, Optional, Tuple, Set

import pandas as pd
import numpy as np

from backend.services.peer_benchmark import PeerBenchmarkService

logger = logging.getLogger(__name__)

# Configurable reference date for all inactivity / age computations
DEFAULT_REFERENCE_DATE = date(2026, 9, 4)


def normalize_name(name: Optional[str]) -> str:
    """Normalize representative/vendor names for reliable matching."""
    if not name or not isinstance(name, str):
        return ""
    # Strip honorifics/prefixes
    n = re.sub(r"^(Shri|Smt\.?|Dr\.?|Prof\.?|Adv\.?)\s+", "", name.strip(), flags=re.IGNORECASE)
    # Collapse whitespace and uppercase
    n = re.sub(r"\s+", " ", n)
    return n.upper().strip()


def normalize_constituency(const: Optional[str]) -> str:
    """Normalize constituency strings."""
    if not const or not isinstance(const, str):
        return ""
    return re.sub(r"\s+", " ", const).upper().strip()


class MasterWorkTableBuilder:
    """Builds the canonical master work dataset with all derived features."""

    def __init__(
        self,
        processed_dir: str,
        reference_date: date = DEFAULT_REFERENCE_DATE,
        min_peer_cohort_size: int = 5,
    ):
        self.processed_dir = processed_dir
        self.reference_date = reference_date
        self.min_peer_cohort_size = min_peer_cohort_size
        self.peer_service = PeerBenchmarkService(min_cohort_size=min_peer_cohort_size)

    def _load_csv(self, filename: str) -> pd.DataFrame:
        p = os.path.join(self.processed_dir, filename)
        if not os.path.exists(p):
            raise FileNotFoundError(f"Processed file not found: {p}")
        return pd.read_csv(p, dtype=str)

    def build_master_table(self) -> pd.DataFrame:
        """Construct the canonical works_master dataframe."""
        # 1. Load cleaned datasets
        df_sanc = self._load_csv("works_sanctioned_cleaned.csv")
        df_exp = self._load_csv("expenditure_cleaned.csv")
        df_comp = self._load_csv("works_completed_cleaned.csv")
        df_alloc = self._load_csv("allocated_limits_cleaned.csv")
        df_cal = self._load_csv("calamity_consents_cleaned.csv")

        # Convert numeric types
        df_sanc["sanction_amount"] = pd.to_numeric(df_sanc["sanction_amount"], errors="coerce")
        df_exp["fund_disbursed_amount"] = pd.to_numeric(df_exp["fund_disbursed_amount"], errors="coerce")
        df_comp["amount_disbursed"] = pd.to_numeric(df_comp["amount_disbursed"], errors="coerce")
        df_alloc["allocated_amount"] = pd.to_numeric(df_alloc["allocated_amount"], errors="coerce")
        df_cal["consent_amount"] = pd.to_numeric(df_cal["consent_amount"], errors="coerce")

        # Fit peer benchmark on sanctioned works
        self.peer_service.fit(df_sanc)

        # 2. Build Global Vendor Statistics from Expenditure
        vendor_global_stats = self._build_vendor_global_stats(df_exp)

        # 3. Aggregate Expenditure by canonical_work_id
        exp_agg = self._aggregate_expenditure(df_exp, vendor_global_stats)

        # 4. Map Sanctioned and Completed dictionaries
        sanc_dict = {
            row["canonical_work_id"]: row.to_dict()
            for _, row in df_sanc.iterrows()
            if pd.notna(row.get("canonical_work_id"))
        }
        comp_dict = {
            row["canonical_work_id"]: row.to_dict()
            for _, row in df_comp.iterrows()
            if pd.notna(row.get("canonical_work_id"))
        }

        # 5. Build MP Allocation lookup table: (norm_mp, norm_const) -> allocated_amount
        alloc_map = {}
        for _, r in df_alloc.iterrows():
            k = (normalize_name(r.get("mp_name")), normalize_constituency(r.get("constituency")))
            alloc_map[k] = r.get("allocated_amount")

        # 6. Build Calamity lookup table: norm_mp -> (count, total_amount)
        calamity_map = defaultdict(lambda: {"count": 0, "amount": 0.0})
        for _, r in df_cal.iterrows():
            norm_mp = normalize_name(r.get("mp_name"))
            if norm_mp:
                amt = r.get("consent_amount") if pd.notna(r.get("consent_amount")) else 0.0
                calamity_map[norm_mp]["count"] += 1
                calamity_map[norm_mp]["amount"] += amt

        # 7. Collect all unique Work IDs (Union across all three datasets)
        all_work_ids = sorted(list(set(sanc_dict.keys()) | set(exp_agg.keys()) | set(comp_dict.keys())))

        # 8. Build master rows
        master_rows: List[Dict[str, Any]] = []

        for wid in all_work_ids:
            s_row = sanc_dict.get(wid)
            c_row = comp_dict.get(wid)
            e_row = exp_agg.get(wid)

            # Source presence flags
            source_sanctioned = s_row is not None
            source_completed = c_row is not None
            source_expenditure = e_row is not None
            source_count = int(source_sanctioned) + int(source_completed) + int(source_expenditure)

            # Core identifying information (cascading hierarchy: Sanctioned -> Completed -> Expenditure)
            work_category = ""
            state = ""
            ida = ""
            mp_name = ""
            constituency = ""
            work_description = ""

            if s_row:
                work_category = s_row.get("work_category") or ""
                state = s_row.get("state") or ""
                ida = s_row.get("ida") or ""
                mp_name = s_row.get("mp_name") or ""
                constituency = s_row.get("constituency") or ""
                work_description = s_row.get("work_description") or ""
            elif c_row:
                work_category = c_row.get("work_category") or ""
                state = c_row.get("state") or ""
                ida = c_row.get("ida") or ""
                mp_name = c_row.get("mp_name") or ""
                constituency = c_row.get("constituency") or ""
                work_description = c_row.get("work_description") or ""
            elif e_row:
                state = e_row.get("state") or ""
                ida = e_row.get("ida") or ""
                mp_name = e_row.get("mp_name") or ""
                constituency = e_row.get("constituency") or ""
                work_description = e_row.get("work_title") or ""

            # Sanctioned specific features
            recommended_date_str = s_row.get("recommended_date") if s_row else None
            sanction_date_str = s_row.get("sanction_date") if s_row else None
            sanction_amount = s_row.get("sanction_amount") if s_row else None
            work_status = s_row.get("work_status") if s_row else None

            # Dates
            rec_date = self._parse_iso_date(recommended_date_str)
            sanc_date = self._parse_iso_date(sanction_date_str)

            sanction_delay_days = None
            if sanc_date and rec_date:
                sanction_delay_days = (sanc_date - rec_date).days

            # Completed specific features
            completion_date_str = c_row.get("completion_date") if c_row else None
            comp_date = self._parse_iso_date(completion_date_str)
            completed_amount = c_row.get("amount_disbursed") if c_row else None
            completed_work_description = c_row.get("work_description") if c_row else None

            evidence_image_available = None
            evidence_data_available = False
            if c_row:
                raw_img_val = c_row.get("evidence_image_available")
                if isinstance(raw_img_val, bool):
                    evidence_image_available = raw_img_val
                elif isinstance(raw_img_val, str):
                    evidence_image_available = raw_img_val.lower() == "true"
                evidence_data_available = True

            completion_duration_days = None
            if comp_date and sanc_date:
                completion_duration_days = (comp_date - sanc_date).days

            # Expenditure aggregated features
            if e_row:
                total_fund_disbursed = e_row["total_fund_disbursed"]
                payment_record_count = e_row["payment_record_count"]
                successful_payment_count = e_row["successful_payment_count"]
                in_progress_payment_count = e_row["in_progress_payment_count"]
                unique_vendor_count = e_row["unique_vendor_count"]
                vendor_names = e_row["vendor_names"]
                primary_vendor_name = e_row["primary_vendor_name"]
                first_expenditure_date = e_row["first_expenditure_date"]
                last_expenditure_date = e_row["last_expenditure_date"]
                vendor_work_count = e_row["vendor_work_count"]
                vendor_total_disbursed = e_row["vendor_total_disbursed"]
                vendor_work_count_same_constituency = e_row["vendor_work_count_same_constituency"]
                vendor_work_count_same_ida = e_row["vendor_work_count_same_ida"]
            else:
                total_fund_disbursed = None
                payment_record_count = 0
                successful_payment_count = 0
                in_progress_payment_count = 0
                unique_vendor_count = 0
                vendor_names = None
                primary_vendor_name = None
                first_expenditure_date = None
                last_expenditure_date = None
                vendor_work_count = None
                vendor_total_disbursed = None
                vendor_work_count_same_constituency = None
                vendor_work_count_same_ida = None

            # Financial derived features
            utilisation_percentage = None
            expenditure_to_sanction_ratio = None
            if total_fund_disbursed is not None and sanction_amount is not None and sanction_amount > 0:
                utilisation_percentage = round((total_fund_disbursed / sanction_amount) * 100, 2)
                expenditure_to_sanction_ratio = round(total_fund_disbursed / sanction_amount, 4)

            completed_disbursement_difference = None
            completed_disbursement_ratio = None
            if completed_amount is not None and sanction_amount is not None and sanction_amount > 0:
                completed_disbursement_difference = round(completed_amount - sanction_amount, 2)
                completed_disbursement_ratio = round((completed_amount / sanction_amount) * 100, 2)

            # Inactivity and Age features
            work_age_since_sanction_days = None
            if sanc_date:
                work_age_since_sanction_days = (self.reference_date - sanc_date).days

            stale_sanction_inactivity_days = None
            if source_sanctioned and not source_completed and not source_expenditure and sanc_date:
                stale_sanction_inactivity_days = (self.reference_date - sanc_date).days

            # Status Consistency
            status_completed_record_present = source_completed
            status_consistency_flag = "NOT_APPLICABLE"
            if source_completed and source_sanctioned:
                if work_status == "Physical Inspection":
                    status_consistency_flag = "COMPLIANCE_STATUS_DESYNCH"
                elif work_status == "Work Completed":
                    status_consistency_flag = "CONSISTENT"
                else:
                    status_consistency_flag = "STATUS_MISMATCH"
            elif source_sanctioned and not source_completed:
                status_consistency_flag = "SANCTIONED_PENDING_COMPLETION"

            # Peer Benchmarking
            peer_res = self.peer_service.benchmark_work(state, work_category, sanction_amount)

            # MP Allocation Join
            norm_mp_key = (normalize_name(mp_name), normalize_constituency(constituency))
            allocated_amount = alloc_map.get(norm_mp_key)
            allocation_match = allocated_amount is not None

            # Calamity Consent Join
            cal_info = calamity_map.get(normalize_name(mp_name), {"count": 0, "amount": 0.0})
            calamity_consent_present = cal_info["count"] > 0
            calamity_consent_count = cal_info["count"]
            calamity_consent_amount = cal_info["amount"]

            # Data Coverage Calculation (0% to 100%)
            data_coverage_percentage = self._compute_data_coverage(
                source_sanctioned=source_sanctioned,
                source_expenditure=source_expenditure,
                source_completed=source_completed,
                sanction_amount=sanction_amount,
                sanc_date=sanc_date,
                rec_date=rec_date,
                evidence_data_available=evidence_data_available,
            )

            # Assemble row
            row_dict = {
                "canonical_work_id": wid,
                "work_category": work_category,
                "state": state,
                "ida": ida,
                "mp_name": mp_name,
                "constituency": constituency,
                "work_description": work_description,
                "recommended_date": recommended_date_str,
                "sanction_date": sanction_date_str,
                "sanction_amount": sanction_amount,
                "work_status": work_status,
                "sanction_delay_days": sanction_delay_days,
                "completion_date": completion_date_str,
                "completed_amount": completed_amount,
                "completed_work_description": completed_work_description,
                "completion_duration_days": completion_duration_days,
                "evidence_image_available": evidence_image_available,
                "evidence_data_available": evidence_data_available,
                "total_fund_disbursed": total_fund_disbursed,
                "payment_record_count": payment_record_count,
                "successful_payment_count": successful_payment_count,
                "in_progress_payment_count": in_progress_payment_count,
                "unique_vendor_count": unique_vendor_count,
                "vendor_names": vendor_names,
                "primary_vendor_name": primary_vendor_name,
                "first_expenditure_date": first_expenditure_date,
                "last_expenditure_date": last_expenditure_date,
                "vendor_work_count": vendor_work_count,
                "vendor_total_disbursed": vendor_total_disbursed,
                "vendor_work_count_same_constituency": vendor_work_count_same_constituency,
                "vendor_work_count_same_ida": vendor_work_count_same_ida,
                "utilisation_percentage": utilisation_percentage,
                "expenditure_to_sanction_ratio": expenditure_to_sanction_ratio,
                "completed_disbursement_difference": completed_disbursement_difference,
                "completed_disbursement_ratio": completed_disbursement_ratio,
                "work_age_since_sanction_days": work_age_since_sanction_days,
                "stale_sanction_inactivity_days": stale_sanction_inactivity_days,
                "status_completed_record_present": status_completed_record_present,
                "status_consistency_flag": status_consistency_flag,
                "peer_count": peer_res["peer_count"],
                "peer_q1": peer_res["peer_q1"],
                "peer_median": peer_res["peer_median"],
                "peer_q3": peer_res["peer_q3"],
                "peer_iqr": peer_res["peer_iqr"],
                "cost_deviation_percentage": peer_res["cost_deviation_percentage"],
                "cost_deviation_status": peer_res["cost_deviation_status"],
                "allocated_amount": allocated_amount,
                "allocation_match": allocation_match,
                "calamity_consent_present": calamity_consent_present,
                "calamity_consent_count": calamity_consent_count,
                "calamity_consent_amount": calamity_consent_amount,
                "source_sanctioned": source_sanctioned,
                "source_expenditure": source_expenditure,
                "source_completed": source_completed,
                "source_count": source_count,
                "data_coverage_percentage": data_coverage_percentage,
            }
            master_rows.append(row_dict)

        df_master = pd.DataFrame(master_rows)
        return df_master

    def _build_vendor_global_stats(self, df_exp: pd.DataFrame) -> Dict[str, Dict[str, Any]]:
        """Calculate global vendor relationship indicators across all expenditure records."""
        stats: Dict[str, Dict[str, Any]] = {}
        grouped = df_exp.groupby("vendor_name")

        for v_name, grp in grouped:
            if not v_name or not isinstance(v_name, str) or v_name.strip() == "":
                continue
            total_works = grp["canonical_work_id"].nunique()
            total_disbursed = grp["fund_disbursed_amount"].sum()

            const_counts = grp.groupby("constituency")["canonical_work_id"].nunique().to_dict()
            ida_counts = grp.groupby("ida")["canonical_work_id"].nunique().to_dict()

            stats[v_name] = {
                "vendor_work_count": total_works,
                "vendor_total_disbursed": round(float(total_disbursed), 2),
                "const_counts": const_counts,
                "ida_counts": ida_counts,
            }
        return stats

    def _aggregate_expenditure(
        self, df_exp: pd.DataFrame, vendor_global_stats: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Dict[str, Any]]:
        """Aggregate multiple expenditure records into a single record per Work ID."""
        exp_agg: Dict[str, Dict[str, Any]] = {}

        grouped = df_exp.groupby("canonical_work_id")
        for wid, grp in grouped:
            total_disbursed = float(grp["fund_disbursed_amount"].sum())
            payment_records = len(grp)
            succ_count = sum(grp["payment_status"] == "Payment Success")
            prog_count = sum(grp["payment_status"] == "Payment In-Progress")

            vendors = sorted(list(set(grp["vendor_name"].dropna().unique())))
            # Remove empty strings
            vendors = [v for v in vendors if v and v.strip()]
            unique_v_count = len(vendors)
            vendor_str = "; ".join(vendors) if vendors else None

            # Primary vendor: vendor receiving largest disbursement for this work
            v_disbursed = grp.groupby("vendor_name")["fund_disbursed_amount"].sum()
            primary_v = v_disbursed.idxmax() if len(v_disbursed) > 0 else None

            # Dates
            exp_dates = grp["expenditure_date"].dropna().tolist()
            first_exp = min(exp_dates) if exp_dates else None
            last_exp = max(exp_dates) if exp_dates else None

            # Contextual info from first row
            first_row = grp.iloc[0]
            work_title = first_row.get("work_title") or ""
            state = first_row.get("state") or ""
            ida = first_row.get("ida") or ""
            mp_name = first_row.get("mp_name") or ""
            constituency = first_row.get("constituency") or ""

            # Vendor global stats
            v_work_count = None
            v_total_disb = None
            v_same_const = None
            v_same_ida = None

            if primary_v and primary_v in vendor_global_stats:
                vg = vendor_global_stats[primary_v]
                v_work_count = vg["vendor_work_count"]
                v_total_disb = vg["vendor_total_disbursed"]
                v_same_const = vg["const_counts"].get(constituency, 0)
                v_same_ida = vg["ida_counts"].get(ida, 0)

            exp_agg[wid] = {
                "total_fund_disbursed": round(total_disbursed, 2),
                "payment_record_count": payment_records,
                "successful_payment_count": succ_count,
                "in_progress_payment_count": prog_count,
                "unique_vendor_count": unique_v_count,
                "vendor_names": vendor_str,
                "primary_vendor_name": primary_v,
                "first_expenditure_date": first_exp,
                "last_expenditure_date": last_exp,
                "vendor_work_count": v_work_count,
                "vendor_total_disbursed": v_total_disb,
                "vendor_work_count_same_constituency": v_same_const,
                "vendor_work_count_same_ida": v_same_ida,
                "work_title": work_title,
                "state": state,
                "ida": ida,
                "mp_name": mp_name,
                "constituency": constituency,
            }
        return exp_agg

    @staticmethod
    def _parse_iso_date(d_str: Optional[str]) -> Optional[date]:
        if not d_str or pd.isna(d_str) or not isinstance(d_str, str):
            return None
        try:
            return datetime.strptime(d_str.strip(), "%Y-%m-%d").date()
        except ValueError:
            return None

    @staticmethod
    def _compute_data_coverage(
        source_sanctioned: bool,
        source_expenditure: bool,
        source_completed: bool,
        sanction_amount: Optional[float],
        sanc_date: Optional[date],
        rec_date: Optional[date],
        evidence_data_available: bool,
    ) -> float:
        """Compute transparent coverage percentage of available monitoring signals.

        Weights:
        - Sanction record present: 25%
        - Sanction amount valid (>0): 15%
        - Sanction date present: 10%
        - Recommended date present: 10%
        - Expenditure data present: 20%
        - Completion data present: 10%
        - Evidence availability status present: 10%
        Sum = 100%
        """
        score = 0.0
        if source_sanctioned:
            score += 25.0
        if sanction_amount is not None and sanction_amount > 0:
            score += 15.0
        if sanc_date is not None:
            score += 10.0
        if rec_date is not None:
            score += 10.0
        if source_expenditure:
            score += 20.0
        if source_completed:
            score += 10.0
        if evidence_data_available:
            score += 10.0
        return round(score, 1)

    def save_master_table(self, output_filepath: str) -> pd.DataFrame:
        """Build and save works_master to CSV."""
        os.makedirs(os.path.dirname(output_filepath), exist_ok=True)
        df_master = self.build_master_table()
        df_master.to_csv(output_filepath, index=False, encoding="utf-8")
        return df_master
