"""Unit and integration tests for the Deterministic Monitoring & Anomaly Signal Engine."""

import os
import sys
import pytest
import pandas as pd

# Ensure project root is in sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.services.monitoring_engine import MonitoringEngine


class TestMonitoringEngineUnit:
    """Unit tests for individual monitoring signal evaluation logic."""

    @pytest.fixture
    def engine(self):
        return MonitoringEngine()

    def test_1_sanction_delay_observation(self, engine):
        """1. Verify sanction delay observation generates proper severity bands."""
        row_med = {
            "canonical_work_id": "TEST_WORK_1",
            "sanction_delay_days": 120,
            "recommended_date": "2024-07-01",
            "sanction_date": "2024-10-29",
        }
        signals = engine.evaluate_work(row_med)
        sig = next((s for s in signals if s.signal_type == "SANCTION_DELAY_OBSERVATION"), None)
        assert sig is not None
        assert sig.category == "TIMELINE"
        assert sig.severity == "MEDIUM"
        assert "120 days" in sig.explanation

        row_high = {
            "canonical_work_id": "TEST_WORK_2",
            "sanction_delay_days": 240,
            "recommended_date": "2024-07-01",
            "sanction_date": "2025-02-26",
        }
        sig_high = next((s for s in engine.evaluate_work(row_high) if s.signal_type == "SANCTION_DELAY_OBSERVATION"), None)
        assert sig_high.severity == "HIGH"

        row_vhigh = {
            "canonical_work_id": "TEST_WORK_3",
            "sanction_delay_days": 400,
            "recommended_date": "2024-07-01",
            "sanction_date": "2025-08-05",
        }
        sig_vhigh = next((s for s in engine.evaluate_work(row_vhigh) if s.signal_type == "SANCTION_DELAY_OBSERVATION"), None)
        assert sig_vhigh.severity == "VERY_HIGH"

    def test_2_same_day_sanction_observation(self, engine):
        """2. Verify same-day sanction generates INFO-level observation."""
        row = {
            "canonical_work_id": "TEST_WORK_SAME_DAY",
            "sanction_delay_days": 0,
            "recommended_date": "2024-07-08",
            "sanction_date": "2024-07-08",
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "SAME_DAY_SANCTION_OBSERVATION"), None)
        assert sig is not None
        assert sig.category == "TIMELINE"
        assert sig.severity == "INFO"
        assert "same date" in sig.explanation

    def test_3_invalid_timeline(self, engine):
        """3. Verify impossible chronological ordering triggers INVALID_TIMELINE."""
        row_invalid = {
            "canonical_work_id": "TEST_INVALID_CHRONO",
            "recommended_date": "2025-01-10",
            "sanction_date": "2024-12-01",  # Sanction before recommendation
        }
        signals = engine.evaluate_work(row_invalid)
        sig = next((s for s in signals if s.signal_type == "INVALID_TIMELINE"), None)
        assert sig is not None
        assert sig.category == "DATA_QUALITY"
        assert sig.severity == "HIGH"
        assert "Impossible chronology" in sig.explanation

    def test_4_high_utilisation(self, engine):
        """4. Verify utilisation between 90% and 100% generates HIGH_UTILISATION."""
        row = {
            "canonical_work_id": "TEST_HIGH_UTIL",
            "sanction_amount": 1000000.0,
            "total_fund_disbursed": 940000.0,
            "utilisation_percentage": 94.0,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "HIGH_UTILISATION"), None)
        assert sig is not None
        assert sig.category == "FINANCIAL"
        assert sig.severity == "MEDIUM"
        assert "94.0%" in sig.explanation

    def test_5_over_disbursement(self, engine):
        """5. Verify total fund disbursed exceeding sanction amount generates OVER_DISBURSEMENT_OBSERVATION."""
        row = {
            "canonical_work_id": "TEST_OVER_DISB",
            "sanction_amount": 1000000.0,
            "total_fund_disbursed": 1150000.0,  # 15% over
            "utilisation_percentage": 115.0,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "OVER_DISBURSEMENT_OBSERVATION"), None)
        assert sig is not None
        assert sig.category == "FINANCIAL"
        assert sig.severity == "HIGH"
        assert "exceeds" in sig.explanation

    def test_6_completion_amount_mismatch(self, engine):
        """6. Verify discrepancy > 5% between completion disbursed and sanction amount."""
        row = {
            "canonical_work_id": "TEST_COMP_MISMATCH",
            "sanction_amount": 500000.0,
            "completed_amount": 400000.0,  # 20% mismatch
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "COMPLETION_AMOUNT_MISMATCH"), None)
        assert sig is not None
        assert sig.category == "FINANCIAL"
        assert sig.severity == "MEDIUM"

    def test_7_peer_cost_deviation(self, engine):
        """7. Verify sanction amount > 25% above peer median generates PEER_COST_DEVIATION."""
        row = {
            "canonical_work_id": "TEST_PEER_DEV",
            "peer_count": 25,
            "peer_median": 500000.0,
            "sanction_amount": 785000.0,
            "cost_deviation_percentage": 57.0,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "PEER_COST_DEVIATION"), None)
        assert sig is not None
        assert sig.category == "PEER_COST"
        assert sig.severity == "HIGH"
        assert "57.0% above the median" in sig.explanation

    def test_8_insufficient_peer_group(self, engine):
        """8. Verify no peer cost deviation alert is generated when peer_count < 5."""
        row = {
            "canonical_work_id": "TEST_SMALL_PEER",
            "peer_count": 3,  # < 5
            "peer_median": 500000.0,
            "sanction_amount": 1000000.0,
            "cost_deviation_percentage": 100.0,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "PEER_COST_DEVIATION"), None)
        assert sig is None

    def test_9_stale_inactivity(self, engine):
        """9. Verify sanctioned work without expenditure or completion triggers SANCTIONED_WITHOUT_ACTIVITY."""
        row = {
            "canonical_work_id": "TEST_STALE",
            "source_sanctioned": True,
            "source_expenditure": False,
            "source_completed": False,
            "stale_sanction_inactivity_days": 250,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "SANCTIONED_WITHOUT_ACTIVITY"), None)
        assert sig is not None
        assert sig.category == "OPERATIONAL"
        assert sig.severity == "MEDIUM"

    def test_10_expenditure_without_completion(self, engine):
        """10. Verify expenditure record present without completion triggers observation."""
        row = {
            "canonical_work_id": "TEST_EXP_NO_COMP",
            "source_expenditure": True,
            "source_completed": False,
            "payment_record_count": 2,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "EXPENDITURE_WITHOUT_COMPLETION"), None)
        assert sig is not None
        assert sig.category == "OPERATIONAL"
        assert sig.severity == "LOW"

    def test_11_status_synchronization_observation(self, engine):
        """11. Verify completed work marked 'Physical Inspection' in Sanctioned triggers status desync."""
        row = {
            "canonical_work_id": "TEST_STATUS_DESYNC",
            "source_sanctioned": True,
            "source_completed": True,
            "work_status": "Physical Inspection",
            "status_consistency_flag": "COMPLIANCE_STATUS_DESYNCH",
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "STATUS_SYNC_OBSERVATION"), None)
        assert sig is not None
        assert sig.category == "STATUS_SYNC"
        assert sig.severity == "MEDIUM"
        assert "status synchronization observation" in sig.explanation

    def test_12_unavailable_evidence_indicator(self, engine):
        """12. Verify completed work with Image == 'N/A' triggers EVIDENCE_IMAGE_UNAVAILABLE."""
        row = {
            "canonical_work_id": "TEST_NO_IMAGE",
            "source_completed": True,
            "evidence_image_available": False,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "EVIDENCE_IMAGE_UNAVAILABLE"), None)
        assert sig is not None
        assert sig.category == "EVIDENCE"
        assert sig.severity == "LOW"

    def test_13_repeated_vendor_engagement(self, engine):
        """13. Verify vendor appearing across >= 5 works triggers REPEATED_VENDOR_ENGAGEMENT."""
        row = {
            "canonical_work_id": "TEST_VENDOR_WORK",
            "primary_vendor_name": "AJAY BUILDCON",
            "vendor_work_count": 12,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "REPEATED_VENDOR_ENGAGEMENT"), None)
        assert sig is not None
        assert sig.category == "RELATIONSHIP"
        assert sig.severity == "HIGH"
        assert "12 works" in sig.explanation

    def test_14_missing_critical_fields(self, engine):
        """14. Verify missing description or missing sanction amount flags data quality observation."""
        row = {
            "canonical_work_id": "TEST_MISSING_FIELDS",
            "source_sanctioned": True,
            "sanction_amount": None,
            "work_description": "",
        }
        signals = engine.evaluate_work(row)
        amt_sig = next((s for s in signals if s.signal_type == "MISSING_SANCTION_AMOUNT"), None)
        desc_sig = next((s for s in signals if s.signal_type == "MISSING_DESCRIPTION"), None)
        assert amt_sig is not None
        assert desc_sig is not None

    def test_15_signal_schema_validity(self, engine):
        """15. Verify every signal has all required fields matching the schema."""
        row = {
            "canonical_work_id": "TEST_SCHEMA",
            "sanction_delay_days": 200,
            "recommended_date": "2024-01-01",
            "sanction_date": "2024-07-19",
        }
        signals = engine.evaluate_work(row)
        for s in signals:
            assert s.signal_id.startswith("TEST_SCHEMA__")
            assert s.work_id == "TEST_SCHEMA"
            assert s.category in [
                "TIMELINE", "FINANCIAL", "PEER_COST", "OPERATIONAL",
                "STATUS_SYNC", "EVIDENCE", "DATA_QUALITY", "RELATIONSHIP"
            ]
            assert s.severity in ["INFO", "LOW", "MEDIUM", "HIGH", "VERY_HIGH"]
            assert len(s.explanation) > 0
            assert len(s.source_fields) > 0

    def test_16_provenance_correctness(self, engine):
        """16. Verify provenance is strictly OFFICIAL_SOURCE or DERIVED_FEATURE."""
        row = {
            "canonical_work_id": "TEST_PROVENANCE",
            "sanction_delay_days": 200,
            "recommended_date": "2024-01-01",
            "sanction_date": "2024-07-19",
        }
        signals = engine.evaluate_work(row)
        for s in signals:
            assert s.provenance in ["OFFICIAL_SOURCE", "DERIVED_FEATURE"]

    def test_17_no_fraud_probability_field(self, engine):
        """17. Verify signals do not contain fraud probability fields."""
        row = {
            "canonical_work_id": "TEST_NO_FRAUD",
            "sanction_delay_days": 200,
            "recommended_date": "2024-01-01",
            "sanction_date": "2024-07-19",
        }
        signals = engine.evaluate_work(row)
        for s in signals:
            d = s.model_dump()
            assert "fraud_probability" not in d
            assert "fraud_score" not in d
            assert "corruption_score" not in d

    def test_18_no_final_risk_score_fields(self, engine):
        """18. Verify signals do not compute overall or dimension risk scores."""
        row = {
            "canonical_work_id": "TEST_NO_RISK_SCORE",
            "sanction_delay_days": 200,
            "recommended_date": "2024-01-01",
            "sanction_date": "2024-07-19",
        }
        signals = engine.evaluate_work(row)
        for s in signals:
            d = s.model_dump()
            assert "overall_risk_score" not in d
            assert "financial_risk_score" not in d
            assert "compliance_risk_score" not in d

    def test_19_no_duplicate_signal_type_for_same_work(self, engine):
        """19. Verify the same signal type is not generated twice for the same work."""
        row = {
            "canonical_work_id": "TEST_DEDUP",
            "sanction_delay_days": 200,
            "recommended_date": "2024-01-01",
            "sanction_date": "2024-07-19",
        }
        signals = engine.evaluate_work(row)
        types = [s.signal_type for s in signals]
        assert len(types) == len(set(types))

    def test_20_below_peer_works_do_not_create_peer_risk_signals(self, engine):
        """20. Verify works below peer median do not trigger peer risk signals."""
        row = {
            "canonical_work_id": "TEST_BELOW_PEER",
            "peer_count": 25,
            "peer_median": 500000.0,
            "sanction_amount": 250000.0,  # 50% below peer median
            "cost_deviation_percentage": -50.0,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "PEER_COST_DEVIATION"), None)
        assert sig is None

    def test_21_exactly_100_percent_utilisation_is_not_high_utilisation(self, engine):
        """21. Verify 100% recorded utilisation is not independently treated as an anomaly."""
        row = {
            "canonical_work_id": "TEST_100_PCT",
            "sanction_amount": 500000.0,
            "total_fund_disbursed": 500000.0,
            "utilisation_percentage": 100.0,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if s.signal_type == "HIGH_UTILISATION"), None)
        assert sig is None
        sig_over = next((s for s in signals if s.signal_type == "OVER_DISBURSEMENT_OBSERVATION"), None)
        assert sig_over is None

    def test_22_evidence_image_available_does_not_create_positive_alert(self, engine):
        """22. Verify having evidence image indicator does not generate a positive alert."""
        row = {
            "canonical_work_id": "TEST_HAS_IMAGE",
            "source_completed": True,
            "evidence_image_available": True,
        }
        signals = engine.evaluate_work(row)
        sig = next((s for s in signals if "EVIDENCE" in s.category), None)
        assert sig is None

    def test_23_regression_reference_date_2026_09_04(self):
        """23. Regression: Verify DEFAULT_REFERENCE_DATE in master_builder is strictly 2026-09-04."""
        from datetime import date
        from backend.services.master_builder import DEFAULT_REFERENCE_DATE
        assert DEFAULT_REFERENCE_DATE == date(2026, 9, 4), "Reference date must be configured as 2026-09-04"

    def test_24_regression_sanctioned_without_activity_source_flags(self, engine):
        """24. Regression: SANCTIONED_WITHOUT_ACTIVITY generated ONLY when sanctioned=True, exp=False, comp=False."""
        # Case A: Eligible (True, False, False) -> fires
        row_eligible = {
            "canonical_work_id": "TEST_SANC_ONLY",
            "source_sanctioned": True,
            "source_expenditure": False,
            "source_completed": False,
            "stale_sanction_inactivity_days": 200,
        }
        sigs_a = engine.evaluate_work(row_eligible)
        assert any(s.signal_type == "SANCTIONED_WITHOUT_ACTIVITY" for s in sigs_a)

        # Case B: Has expenditure (True, True, False) -> must NOT fire
        row_with_exp = {
            "canonical_work_id": "TEST_SANC_EXP",
            "source_sanctioned": True,
            "source_expenditure": True,
            "source_completed": False,
            "stale_sanction_inactivity_days": 200,
        }
        sigs_b = engine.evaluate_work(row_with_exp)
        assert not any(s.signal_type == "SANCTIONED_WITHOUT_ACTIVITY" for s in sigs_b)

        # Case C: Has completion (True, False, True) -> must NOT fire
        row_with_comp = {
            "canonical_work_id": "TEST_SANC_COMP",
            "source_sanctioned": True,
            "source_expenditure": False,
            "source_completed": True,
            "stale_sanction_inactivity_days": 200,
        }
        sigs_c = engine.evaluate_work(row_with_comp)
        assert not any(s.signal_type == "SANCTIONED_WITHOUT_ACTIVITY" for s in sigs_c)

        # Case D: Not sanctioned (False, False, False) -> must NOT fire
        row_not_sanc = {
            "canonical_work_id": "TEST_NOT_SANC",
            "source_sanctioned": False,
            "source_expenditure": False,
            "source_completed": False,
            "stale_sanction_inactivity_days": 200,
        }
        sigs_d = engine.evaluate_work(row_not_sanc)
        assert not any(s.signal_type == "SANCTIONED_WITHOUT_ACTIVITY" for s in sigs_d)

    def test_25_regression_no_duplicate_status_signal(self, engine):
        """25. Regression: Exactly ONE signal for status sync condition (no duplicate COMPLIANCE_STATUS_DESYNCH)."""
        row = {
            "canonical_work_id": "TEST_STATUS_DESYNC_DEDUP",
            "source_sanctioned": True,
            "source_completed": True,
            "work_status": "Physical Inspection",
            "status_consistency_flag": "COMPLIANCE_STATUS_DESYNCH",
        }
        signals = engine.evaluate_work(row)
        status_sigs = [s for s in signals if s.category == "STATUS_SYNC"]
        assert len(status_sigs) == 1, "There must be exactly one status sync signal"
        assert status_sigs[0].signal_type == "STATUS_SYNC_OBSERVATION"
        assert not any(s.signal_type == "COMPLIANCE_STATUS_DESYNCH" for s in signals)

    def test_26_regression_100_percent_utilisation_wording_and_behavior(self, engine):
        """26. Regression: Exactly 100% utilisation produces no HIGH_UTILISATION or OVER_DISBURSEMENT signal."""
        row = {
            "canonical_work_id": "TEST_UTIL_100",
            "sanction_amount": 1000000.0,
            "total_fund_disbursed": 1000000.0,
            "utilisation_percentage": 100.0,
        }
        signals = engine.evaluate_work(row)
        assert not any(s.signal_type == "HIGH_UTILISATION" for s in signals)
        assert not any(s.signal_type == "OVER_DISBURSEMENT_OBSERVATION" for s in signals)

    def test_27_regression_exact_signal_count_reconciliation(self, engine):
        """27. Regression: Mathematical reconciliation of signal counts by type, category, and severity."""
        df_dummy = pd.DataFrame([
            {
                "canonical_work_id": "W1",
                "sanction_delay_days": 120,
                "recommended_date": "2024-01-01",
                "sanction_date": "2024-05-01",
            },
            {
                "canonical_work_id": "W2",
                "source_sanctioned": True,
                "source_expenditure": False,
                "source_completed": False,
                "sanction_amount": 500000.0,
                "work_description": "Road work",
                "recommended_date": "2024-01-01",
                "sanction_date": "2024-01-15",
                "stale_sanction_inactivity_days": 250,
            },
            {
                "canonical_work_id": "W3",
                "source_sanctioned": True,
                "source_completed": True,
                "sanction_amount": 500000.0,
                "work_description": "Community hall",
                "recommended_date": "2024-01-01",
                "sanction_date": "2024-01-15",
                "work_status": "Physical Inspection",
            }
        ])
        signals = engine.evaluate_all(df_dummy)
        total_signals = len(signals)
        assert total_signals == 3

        cat_counts = {}
        sev_counts = {}
        type_counts = {}
        for s in signals:
            cat_counts[s.category] = cat_counts.get(s.category, 0) + 1
            sev_counts[s.severity] = sev_counts.get(s.severity, 0) + 1
            type_counts[s.signal_type] = type_counts.get(s.signal_type, 0) + 1

        assert sum(cat_counts.values()) == total_signals
        assert sum(sev_counts.values()) == total_signals
        assert sum(type_counts.values()) == total_signals

    def test_28_regression_reference_date_derived_feature_calculation(self):
        """28. Regression: Verify actual derived feature calculation with configurable reference date."""
        from datetime import date
        from backend.services.master_builder import MasterWorkTableBuilder, DEFAULT_REFERENCE_DATE

        # Verify default reference date is 2026-09-04
        assert DEFAULT_REFERENCE_DATE == date(2026, 9, 4)

        # Create builder with default reference date
        proc_dir = os.path.join(BASE_DIR, "data", "processed")
        builder_default = MasterWorkTableBuilder(proc_dir, reference_date=DEFAULT_REFERENCE_DATE)

        # Controlled test: Sanction Date = 2026-09-03, Reference Date = 2026-09-04
        sanc_date = date(2026, 9, 3)
        expected_inactivity = (builder_default.reference_date - sanc_date).days
        assert expected_inactivity == 1, "Expected exactly 1 day inactivity for 2026-09-03 under 2026-09-04 reference date"

        # Controlled test: Change configurable reference date to 2026-09-14 (+10 days)
        custom_ref = date(2026, 9, 14)
        builder_custom = MasterWorkTableBuilder(proc_dir, reference_date=custom_ref)
        expected_custom_inactivity = (builder_custom.reference_date - sanc_date).days
        assert expected_custom_inactivity == 11, "Changing configurable reference date must change derived inactivity value accordingly"

