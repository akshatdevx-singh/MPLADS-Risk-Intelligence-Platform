"""Unit and integration tests for Master Work Table and Derived Feature Pipeline."""

import os
import sys
from datetime import date
import pytest
import pandas as pd
import numpy as np

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.services.master_builder import MasterWorkTableBuilder, DEFAULT_REFERENCE_DATE
from backend.services.peer_benchmark import PeerBenchmarkService


class TestMasterBuilderPipeline:
    """Validate canonical master table construction and derived features."""

    @pytest.fixture(scope="module")
    def master_df(self):
        proc_dir = os.path.join(BASE_DIR, "data", "processed")
        builder = MasterWorkTableBuilder(proc_dir, reference_date=DEFAULT_REFERENCE_DATE)
        df = builder.build_master_table()
        return df

    def test_1_master_grain_is_one_row_per_work_id(self, master_df):
        """1. Verify master grain is exactly one row per canonical_work_id."""
        assert len(master_df) == master_df["canonical_work_id"].nunique()

    def test_2_no_duplicate_canonical_work_ids(self, master_df):
        """2. Verify no duplicate canonical_work_id exists."""
        dups = master_df["canonical_work_id"].duplicated().sum()
        assert dups == 0

    def test_3_all_sanctioned_work_ids_represented(self, master_df):
        """3. Verify all 22,000 sanctioned Work IDs are represented."""
        sanct_represented = master_df["source_sanctioned"].sum()
        assert sanct_represented == 22000

    def test_4_all_expenditure_work_ids_represented(self, master_df):
        """4. Verify all 4,719 unique expenditure Work IDs are represented."""
        exp_represented = master_df["source_expenditure"].sum()
        assert exp_represented == 4719

    def test_5_all_completed_work_ids_represented(self, master_df):
        """5. Verify all 3,000 completed Work IDs are represented."""
        comp_represented = master_df["source_completed"].sum()
        assert comp_represented == 3000

    def test_6_union_is_precisely_26081(self, master_df):
        """6. Verify union across all sources is precisely 26,081 unique Work IDs."""
        assert len(master_df) == 26081

    def test_7_expenditure_aggregation_does_not_multiply_rows(self, master_df):
        """7. Verify expenditure aggregation does not create duplicate rows for multiple payments."""
        assert len(master_df) == 26081
        multi_pay_works = master_df[master_df["payment_record_count"] > 1]
        assert len(multi_pay_works) > 0
        # Assert each multi-payment work still appears only once
        assert multi_pay_works["canonical_work_id"].nunique() == len(multi_pay_works)

    def test_8_payment_record_counts_correct(self, master_df):
        """8. Verify payment record counts match expenditure source."""
        total_payments = master_df["payment_record_count"].sum()
        assert total_payments == 6000  # Matches exactly 6,000 expenditure records

    def test_9_missing_expenditure_does_not_become_fake_zero(self, master_df):
        """9. Verify missing expenditure does not become fake zero."""
        no_exp = master_df[~master_df["source_expenditure"]]
        # total_fund_disbursed must be null/NaN for works without expenditure
        assert no_exp["total_fund_disbursed"].isna().all()
        # payment_record_count is 0
        assert (no_exp["payment_record_count"] == 0).all()

    def test_10_missing_completed_amount_remains_null(self, master_df):
        """10. Verify missing completed amount remains null and is not zeroed."""
        no_comp = master_df[~master_df["source_completed"]]
        assert no_comp["completed_amount"].isna().all()

        # Also check the 3 raw completed rows that had empty amount
        comp_works = master_df[master_df["source_completed"]]
        assert comp_works["completed_amount"].isna().sum() == 3

    def test_11_date_derived_features_mathematically_correct(self, master_df):
        """11. Verify date-derived features are mathematically accurate."""
        with_delay = master_df.dropna(subset=["sanction_date", "recommended_date", "sanction_delay_days"])
        sample = with_delay.iloc[0]
        d_sanc = pd.to_datetime(sample["sanction_date"]).date()
        d_rec = pd.to_datetime(sample["recommended_date"]).date()
        expected_diff = (d_sanc - d_rec).days
        assert sample["sanction_delay_days"] == expected_diff

        with_dur = master_df.dropna(subset=["completion_date", "sanction_date", "completion_duration_days"])
        sample_dur = with_dur.iloc[0]
        d_comp = pd.to_datetime(sample_dur["completion_date"]).date()
        d_sanc2 = pd.to_datetime(sample_dur["sanction_date"]).date()
        expected_dur = (d_comp - d_sanc2).days
        assert sample_dur["completion_duration_days"] == expected_dur

    def test_12_peer_groups_enforce_minimum_n_5(self):
        """12. Verify peer groups enforce minimum N >= 5."""
        dummy_df = pd.DataFrame([
            {"state": "SmallState", "work_category": "CatA", "sanction_amount": 1000.0},
            {"state": "SmallState", "work_category": "CatA", "sanction_amount": 2000.0},
            {"state": "SmallState", "work_category": "CatA", "sanction_amount": 3000.0},
        ])  # N=3 (< 5)
        service = PeerBenchmarkService(min_cohort_size=5)
        service.fit(dummy_df)
        res = service.benchmark_work("SmallState", "CatA", 2000.0)
        assert res["peer_count"] is None
        assert res["cost_deviation_status"] == "INSUFFICIENT_PEERS"

    def test_13_mp_allocation_join_does_not_duplicate_rows(self, master_df):
        """13. Verify MP allocation join preserves 1-to-1 work rows without duplication."""
        assert len(master_df) == 26081
        assert "allocated_amount" in master_df.columns
        assert "allocation_match" in master_df.columns
        # For all sanctioned works, allocation_match must be True
        sanc_works = master_df[master_df["source_sanctioned"]]
        assert sanc_works["allocation_match"].all()

    def test_14_source_flags_are_correct(self, master_df):
        """14. Verify source flags correctly reflect source dataset presence."""
        assert set(master_df["source_sanctioned"].unique()).issubset({True, False})
        assert set(master_df["source_expenditure"].unique()).issubset({True, False})
        assert set(master_df["source_completed"].unique()).issubset({True, False})
        assert (master_df["source_count"] == (
            master_df["source_sanctioned"].astype(int) +
            master_df["source_expenditure"].astype(int) +
            master_df["source_completed"].astype(int)
        )).all()

    def test_15_reference_date_is_configurable(self):
        """15. Verify reference date is configurable and not hardcoded."""
        proc_dir = os.path.join(BASE_DIR, "data", "processed")
        custom_ref = date(2027, 1, 1)
        builder = MasterWorkTableBuilder(proc_dir, reference_date=custom_ref)
        assert builder.reference_date == custom_ref

    def test_16_no_fabricated_physical_progress_field(self, master_df):
        """16. Verify no artificial physical progress field exists."""
        cols = [c.lower() for c in master_df.columns]
        assert "physical_progress" not in cols
        assert "physical_progress_percentage" not in cols
        assert "progress_percentage" not in cols

    def test_17_no_fraud_probability_field(self, master_df):
        """17. Verify no fraud probability field exists."""
        cols = [c.lower() for c in master_df.columns]
        assert "fraud_probability" not in cols
        assert "fraud_score" not in cols
        assert "corruption_score" not in cols

    def test_18_no_supervised_fraud_label_exists(self, master_df):
        """18. Verify no supervised fraud label exists."""
        cols = [c.lower() for c in master_df.columns]
        assert "is_fraud" not in cols
        assert "fraud_label" not in cols
        assert "fraud_flag" not in cols
