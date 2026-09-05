"""Tests for Phase 2 Localized Administrative District Peer Benchmarking."""

import pytest
import pandas as pd
import numpy as np
from backend.services.localized_benchmark import (
    LocalizedBenchmarkService,
    extract_district_from_ida,
)
from backend.services.risk_repository import repository


class TestLocalizedPeerBenchmark:
    """Unit and integration test suite for localized peer benchmarking."""

    def test_extract_district_from_ida(self):
        """Validates deterministic extraction of district from official IDA strings."""
        assert extract_district_from_ida("Ahmedabad(DISTRICT COLLECTOR AHMADABAD_IDA)") == "Ahmedabad"
        assert extract_district_from_ida("VADODARA(DISTRICT COLLECTOR VADODARA_IDA)") == "VADODARA"
        assert extract_district_from_ida("South 24 Parganas(DISTRICT MAGISTRATE SOUTH TWENTY FOUR PARGANAS_IDA)") == "South 24 Parganas"
        assert extract_district_from_ida(None) == "UNKNOWN"
        assert extract_district_from_ida("") == "UNKNOWN"

    def test_district_peer_selected_when_n_ge_5(self):
        """Condition 1: District cohort with N >= 5 is selected."""
        data = []
        # Create 6 works in District A, Category Road
        for i in range(1, 7):
            data.append({
                "canonical_work_id": f"W{i}",
                "state": "StateX",
                "ida": "DistA(COLLECTOR_IDA)",
                "work_category": "Road",
                "sanction_amount": 100000.0 * i,
            })
        df = pd.DataFrame(data)
        service = LocalizedBenchmarkService(min_cohort_size=5).fit_from_dataframe(df)

        res = service.calculate_work_benchmark("W1")
        assert res["peer_level"] == "DISTRICT_CATEGORY"
        assert res["peer_area"] == "DistA"
        # 6 works total, excluding target W1 gives 5 peers
        assert res["comparable_works_count"] == 5

    def test_fallback_to_state_when_district_n_lt_5(self):
        """Condition 2: District cohort with N < 5 falls back to State + Category."""
        data = []
        # District A has only 3 works (N < 5)
        for i in range(1, 4):
            data.append({
                "canonical_work_id": f"WA{i}",
                "state": "StateX",
                "ida": "DistA(COLLECTOR_IDA)",
                "work_category": "Road",
                "sanction_amount": 100000.0,
            })
        # District B has 4 works in same state and category (Total in State = 7)
        for i in range(1, 5):
            data.append({
                "canonical_work_id": f"WB{i}",
                "state": "StateX",
                "ida": "DistB(COLLECTOR_IDA)",
                "work_category": "Road",
                "sanction_amount": 200000.0,
            })
        df = pd.DataFrame(data)
        service = LocalizedBenchmarkService(min_cohort_size=5).fit_from_dataframe(df)

        # For WA1: District A has only 2 peers (< 5), but State has 6 peers (>= 5)
        res = service.calculate_work_benchmark("WA1")
        assert res["peer_level"] == "STATE_CATEGORY_FALLBACK"
        assert "StateX" in res["peer_area"]
        assert res["comparable_works_count"] == 6

    def test_both_insufficient_returns_insufficient_peer_data(self):
        """Condition 3: When neither District nor State has N >= 5, returns INSUFFICIENT_PEER_DATA."""
        data = [
            {"canonical_work_id": "W1", "state": "SmallState", "ida": "Dist1(IDA)", "work_category": "Special", "sanction_amount": 50000.0},
            {"canonical_work_id": "W2", "state": "SmallState", "ida": "Dist1(IDA)", "work_category": "Special", "sanction_amount": 60000.0},
        ]
        df = pd.DataFrame(data)
        service = LocalizedBenchmarkService(min_cohort_size=5).fit_from_dataframe(df)

        res = service.calculate_work_benchmark("W1")
        assert res["peer_level"] == "INSUFFICIENT_PEER_DATA"
        assert res["peer_median"] is None
        assert res["cost_deviation_percentage"] is None

    def test_target_work_excluded_from_own_peer_median(self):
        """Condition 4: Target work is strictly excluded from its own peer statistics."""
        data = [
            {"canonical_work_id": "T1", "state": "StateA", "ida": "Dist1(IDA)", "work_category": "Civil", "sanction_amount": 1000000.0},  # Huge outlier
            {"canonical_work_id": "P1", "state": "StateA", "ida": "Dist1(IDA)", "work_category": "Civil", "sanction_amount": 100000.0},
            {"canonical_work_id": "P2", "state": "StateA", "ida": "Dist1(IDA)", "work_category": "Civil", "sanction_amount": 100000.0},
            {"canonical_work_id": "P3", "state": "StateA", "ida": "Dist1(IDA)", "work_category": "Civil", "sanction_amount": 100000.0},
            {"canonical_work_id": "P4", "state": "StateA", "ida": "Dist1(IDA)", "work_category": "Civil", "sanction_amount": 100000.0},
            {"canonical_work_id": "P5", "state": "StateA", "ida": "Dist1(IDA)", "work_category": "Civil", "sanction_amount": 100000.0},
        ]
        df = pd.DataFrame(data)
        service = LocalizedBenchmarkService(min_cohort_size=5).fit_from_dataframe(df)

        # Peer median for T1 should be computed strictly on P1-P5 (all 100,000.0), so median must be 100,000.0
        res = service.calculate_work_benchmark("T1")
        assert res["comparable_works_count"] == 5
        assert res["peer_median"] == 100000.0
        assert res["cost_deviation_percentage"] == 900.0  # (1,000,000 - 100,000) / 100,000 * 100 = +900%

    def test_median_calculation_robustness(self):
        """Condition 5: Median calculation is mathematically accurate."""
        # 5 peers with amounts [10, 20, 30, 40, 1000]
        # Target work = 30
        amounts = [10.0, 20.0, 30.0, 40.0, 1000.0]
        data = [{"canonical_work_id": f"P{i}", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": a} for i, a in enumerate(amounts)]
        data.append({"canonical_work_id": "Target", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 30.0})

        df = pd.DataFrame(data)
        service = LocalizedBenchmarkService(min_cohort_size=5).fit_from_dataframe(df)
        res = service.calculate_work_benchmark("Target")

        # Median of [10, 20, 30, 40, 1000] is 30.0
        assert res["peer_median"] == 30.0
        assert res["cost_deviation_percentage"] == 0.0

    def test_positive_and_negative_deviation_signs(self):
        """Condition 6 & 7: Positive and negative deviation signs are preserved."""
        data = [
            {"canonical_work_id": "P1", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 100.0},
            {"canonical_work_id": "P2", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 100.0},
            {"canonical_work_id": "P3", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 100.0},
            {"canonical_work_id": "P4", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 100.0},
            {"canonical_work_id": "P5", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 100.0},
            {"canonical_work_id": "HighWork", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 300.0},  # +200%
            {"canonical_work_id": "LowWork", "state": "S", "ida": "D(IDA)", "work_category": "C", "sanction_amount": 80.0},    # -20%
        ]
        df = pd.DataFrame(data)
        service = LocalizedBenchmarkService(min_cohort_size=5).fit_from_dataframe(df)

        res_high = service.calculate_work_benchmark("HighWork")
        assert res_high["cost_deviation_percentage"] == 200.0

        res_low = service.calculate_work_benchmark("LowWork")
        assert res_low["cost_deviation_percentage"] == -20.0

    def test_existing_priority_score_and_dimensions_unchanged(self):
        """Condition 8: Existing canonical Priority Score remains 100% identical."""
        if not repository.is_ready:
            repository.initialize()
        repository.ensure_ready()
        work_id = "WS/MP18058/2025-2026/161044"
        risk = repository.get_work_risk(work_id)

        # Priority score must remain exactly 79.0 with band SERIOUS
        assert risk["overall_priority"] == 79.0
        assert risk["priority_band"] == "SERIOUS"
        assert risk["evidence_strength"] == "STRONG"
        assert risk["dimensions"]["Financial"]["score"] == 99.0
        assert risk["dimensions"]["Compliance"]["score"] == 70.0
        assert risk["dimensions"]["Operational"]["score"] == 63.0

        # Localized benchmark must be present as a parallel informational object
        assert "localized_benchmark" in risk
        assert risk["localized_benchmark"]["peer_level"] == "DISTRICT_CATEGORY"
        assert risk["localized_benchmark"]["peer_area"] == "VADODARA"
        assert risk["localized_benchmark"]["is_demo_feature"] is True

    def test_endpoint_local_benchmark(self):
        """Validates GET /api/works/{work_id}/local-benchmark endpoint."""
        from fastapi.testclient import TestClient
        from backend.main import app

        with TestClient(app) as client:
            resp = client.get("/api/works/WS%2FMP18058%2F2025-2026%2F161044/local-benchmark")
            assert resp.status_code == 200
            data = resp.json()
            assert data["work_id"] == "WS/MP18058/2025-2026/161044"
            assert data["district"] == "VADODARA"
            assert data["peer_level"] == "DISTRICT_CATEGORY"
            assert data["comparable_works_count"] == 58
            assert data["peer_median"] == 428850.0
            assert data["is_demo_feature"] is True
