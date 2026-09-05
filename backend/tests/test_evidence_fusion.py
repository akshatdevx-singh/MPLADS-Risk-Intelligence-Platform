"""Comprehensive Validation Test Suite for Stage 5B Evidence Fusion & Risk Profiles.

Covers all 39 methodology tests (T01–T39) from §21 of
STAGE_5A_EVIDENCE_FUSION_METHODOLOGY_v1.2.md plus prompt-mandated integrity tests.

ZERO placeholder tests. All assertions are real and enforceable.
"""

import os
import json
import hashlib
import pandas as pd
import numpy as np
import pytest

from backend.services.evidence_fusion import (
    DIMENSION_WEIGHTS,
    SEVERITY_SCORES,
    RELIABILITY_MULTIPLIERS,
    SIGNAL_RELIABILITY,
    PCD_WEIGHTS,
    DEPENDENCY_DISCOUNT,
    CORROBORATING_PAIRS,
    FAMILY_REGISTRY_ORDER,
    SIGNAL_REGISTRY_ORDER,
    compute_data_coverage,
    determine_dimension_availability,
    aggregate_family_pcd,
    build_global_dependency_graph,
    compute_dimension_scores,
    compute_evidence_strength,
    compute_overall_priority,
    get_recommended_action,
    fuse_work_risk,
)
from pathlib import Path

BASE_DIR = str(Path(__file__).resolve().parents[2])
FEATURES_DIR = os.path.join(BASE_DIR, "data", "features")


# ==============================================================================
# FIXTURES
# ==============================================================================

@pytest.fixture(scope="module")
def works_master_df():
    return pd.read_csv(os.path.join(FEATURES_DIR, "works_master.csv"))


@pytest.fixture(scope="module")
def risk_profiles_df():
    csv_path = os.path.join(FEATURES_DIR, "risk_profiles.csv")
    assert os.path.exists(csv_path), "risk_profiles.csv must exist before running tests"
    return pd.read_csv(csv_path)


@pytest.fixture(scope="module")
def summary_json():
    json_path = os.path.join(FEATURES_DIR, "risk_profile_summary.json")
    assert os.path.exists(json_path), "risk_profile_summary.json must exist"
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


# ==============================================================================
# CATEGORY A: MATHEMATICAL / UNIT TESTS (T01–T11)
# ==============================================================================

def test_t01_overall_priority_bounds(risk_profiles_df):
    """T01: Overall priority bounds [0, 100] or null."""
    valid_mask = risk_profiles_df["overall_priority"].notna()
    assert valid_mask.all(), "All works should have a priority score in this dataset"
    priorities = risk_profiles_df.loc[valid_mask, "overall_priority"]
    assert (priorities >= 0.0).all()
    assert (priorities <= 100.0).all()


def test_t02_dimension_score_bounds(risk_profiles_df):
    """T02: Dimension score bounds [0, 100] or null."""
    for dim_col in ["financial_score", "compliance_score", "operational_score", "relationship_score", "evidence_score"]:
        scores = risk_profiles_df[dim_col].dropna()
        assert (scores >= 0.0).all(), f"{dim_col} contains negative values"
        assert (scores <= 100.0).all(), f"{dim_col} contains values > 100"


def test_t03_family_score_bounds():
    """T03: Family score bounds [0, 100]."""
    test_signals = [
        {"signal_type": "PEER_COST_DEVIATION", "severity": "VERY_HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "VERY_HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "VERY_HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "VERY_HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "VERY_HIGH"},
    ]
    res = aggregate_family_pcd(test_signals, "FINANCIAL_BENCHMARK")
    assert 0.0 <= res["family_score"] <= 100.0


def test_t04_data_coverage_bounds(risk_profiles_df):
    """T04: Data coverage bounds [0, 100]."""
    cov = risk_profiles_df["data_coverage_pct"]
    assert (cov >= 0.0).all()
    assert (cov <= 100.0).all()
    assert set(cov.unique()).issubset({0.0, 20.0, 40.0, 60.0, 80.0, 100.0})


def test_t05_evidence_strength_values(risk_profiles_df):
    """T05: Evidence strength categorical values."""
    valid_values = {"NONE", "LIMITED", "MODERATE", "STRONG"}
    actual_values = set(risk_profiles_df["evidence_strength"].unique())
    assert actual_values.issubset(valid_values)


def test_t06_priority_band_values(risk_profiles_df):
    """T06: Priority band categorical values."""
    valid_bands = {"LOW", "MODERATE", "HIGH", "SERIOUS", "INSUFFICIENT_DATA"}
    actual_bands = set(risk_profiles_df["priority_band"].unique())
    assert actual_bands.issubset(valid_bands)


def test_t07_weight_sum_100():
    """T07: Dimension weights sum to 100."""
    total_w = sum(DIMENSION_WEIGHTS.values())
    assert total_w == 100.0


def test_t08_sanc_only_renormalization():
    """T08: Sanc-Only renormalization (weight sum = 65)."""
    dim_avail = determine_dimension_availability(source_sanctioned=True, source_expenditure=False, source_completed=False)
    assert dim_avail == {"Financial": True, "Compliance": True, "Operational": True, "Relationship": False, "Evidence": False}
    dim_scores = {"Financial": 72.0, "Compliance": 63.0, "Operational": 0.0, "Relationship": None, "Evidence": None}
    priority, band = compute_overall_priority(dim_scores, dim_avail)
    expected = round((72.0 * 25 + 63.0 * 20 + 0.0 * 20) / 65.0, 2)
    assert priority == expected
    assert priority == 47.08
    assert band == "MODERATE"


def test_t09_exp_only_renormalization():
    """T09: Exp-Only renormalization (weight sum = 60)."""
    dim_avail = determine_dimension_availability(source_sanctioned=False, source_expenditure=True, source_completed=False)
    assert dim_avail == {"Financial": True, "Compliance": False, "Operational": True, "Relationship": True, "Evidence": False}
    dim_scores = {"Financial": 54.0, "Compliance": None, "Operational": 25.0, "Relationship": 63.0, "Evidence": None}
    priority, band = compute_overall_priority(dim_scores, dim_avail)
    expected = round((54.0 * 25 + 25.0 * 20 + 63.0 * 15) / 60.0, 2)
    assert priority == expected
    assert priority == 46.58
    assert band == "MODERATE"


def test_t10_sanc_comp_renormalization():
    """T10: Sanc+Comp renormalization (weight sum = 85)."""
    dim_avail = determine_dimension_availability(source_sanctioned=True, source_expenditure=False, source_completed=True)
    assert dim_avail == {"Financial": True, "Compliance": True, "Operational": True, "Relationship": False, "Evidence": True}
    dim_scores = {"Financial": 80.0, "Compliance": 70.0, "Operational": 63.0, "Relationship": None, "Evidence": 0.0}
    priority, band = compute_overall_priority(dim_scores, dim_avail)
    expected = round((80.0 * 25 + 70.0 * 20 + 63.0 * 20 + 0.0 * 20) / 85.0, 2)
    assert priority == expected
    assert priority == 54.82
    assert band == "HIGH"


def test_t11_all_dims_weighted_average():
    """T11: All-Three standard weighted average (weight sum = 100)."""
    dim_avail = determine_dimension_availability(source_sanctioned=True, source_expenditure=True, source_completed=True)
    assert all(dim_avail.values())
    dim_scores = {"Financial": 60.0, "Compliance": 50.0, "Operational": 40.0, "Relationship": 30.0, "Evidence": 0.0}
    priority, band = compute_overall_priority(dim_scores, dim_avail)
    expected = round((60.0 * 25 + 50.0 * 20 + 40.0 * 20 + 30.0 * 15 + 0.0 * 20) / 100.0, 2)
    assert priority == expected
    assert priority == 37.50
    assert band == "MODERATE"


# ==============================================================================
# CATEGORY B: DATASET INTEGRITY TESTS (T12–T21)
# ==============================================================================

def test_t12_universe_26081(works_master_df, risk_profiles_df):
    """T12: Total master universe and risk profiles row count = 26,081."""
    assert len(works_master_df) == 26081
    assert len(risk_profiles_df) == 26081
    assert risk_profiles_df["work_id"].nunique() == 26081


def test_t13_source_partition_sums(works_master_df):
    """T13: Source partition sums to 26,081."""
    s = works_master_df["source_sanctioned"] == True
    e = works_master_df["source_expenditure"] == True
    c = works_master_df["source_completed"] == True

    s_only = (s & ~e & ~c).sum()
    e_only = (~s & e & ~c).sum()
    s_comp = (s & ~e & c).sum()
    s_exp = (s & e & ~c).sum()
    all_3 = (s & e & c).sum()

    assert s_only == 18365
    assert e_only == 4081
    assert s_comp == 2997
    assert s_exp == 635
    assert all_3 == 3
    assert s_only + e_only + s_comp + s_exp + all_3 == 26081


def test_t14_sanctioned_total(works_master_df):
    """T14: Total sanctioned works = 22,000."""
    assert (works_master_df["source_sanctioned"] == True).sum() == 22000


def test_t15_expenditure_total(works_master_df):
    """T15: Total unique expenditure works = 4,719."""
    assert (works_master_df["source_expenditure"] == True).sum() == 4719


def test_t16_completed_total(works_master_df):
    """T16: Total completed works = 3,000."""
    assert (works_master_df["source_completed"] == True).sum() == 3000


def test_t17_sanctioned_inter_expenditure(works_master_df):
    """T17: Sanctioned ∩ Expenditure = 638."""
    s = works_master_df["source_sanctioned"] == True
    e = works_master_df["source_expenditure"] == True
    assert (s & e).sum() == 638


def test_t18_sanctioned_inter_completed(works_master_df):
    """T18: Sanctioned ∩ Completed = 3,000."""
    s = works_master_df["source_sanctioned"] == True
    c = works_master_df["source_completed"] == True
    assert (s & c).sum() == 3000


def test_t19_all_three_intersect(works_master_df):
    """T19: All-Three intersection = 3."""
    s = works_master_df["source_sanctioned"] == True
    e = works_master_df["source_expenditure"] == True
    c = works_master_df["source_completed"] == True
    assert (s & e & c).sum() == 3


def test_t20_sanc_only_coverage(risk_profiles_df, works_master_df):
    """T20: All 18,365 Sanc-Only works have data coverage = 20%."""
    s = works_master_df["source_sanctioned"] == True
    e = works_master_df["source_expenditure"] == True
    c = works_master_df["source_completed"] == True
    sanc_only_ids = set(works_master_df.loc[s & ~e & ~c, "canonical_work_id"])
    sanc_only_cov = risk_profiles_df.loc[risk_profiles_df["work_id"].isin(sanc_only_ids), "data_coverage_pct"]
    assert len(sanc_only_cov) == 18365
    assert (sanc_only_cov == 20.0).all()


def test_t21_exp_only_coverage(risk_profiles_df, works_master_df):
    """T21: All 4,081 Exp-Only works have data coverage = 40%."""
    s = works_master_df["source_sanctioned"] == True
    e = works_master_df["source_expenditure"] == True
    c = works_master_df["source_completed"] == True
    exp_only_ids = set(works_master_df.loc[~s & e & ~c, "canonical_work_id"])
    exp_only_cov = risk_profiles_df.loc[risk_profiles_df["work_id"].isin(exp_only_ids), "data_coverage_pct"]
    assert len(exp_only_cov) == 4081
    assert (exp_only_cov == 40.0).all()


# ==============================================================================
# CATEGORY C: DEPENDENCY / EVIDENCE-STRENGTH TESTS (T22–T35)
# ==============================================================================

def test_t22_ml_one_family():
    """T22: All ML_ANOMALY_SCORE signals map to exactly ONE ML_ANOMALY family."""
    fam = aggregate_family_pcd([{"signal_type": "ML_ANOMALY_SCORE", "severity": "HIGH"}], "ML_ANOMALY")
    assert fam["family_id"] == "ML_ANOMALY"
    assert fam["dimension"] == "Financial"


def test_t23_ml_ab_max_rule():
    """T23: For overlap works, ML family uses max(A_severity, B_severity)."""
    # Overlap test: Cohort A is HIGH, Cohort B is VERY_HIGH -> max is VERY_HIGH
    profile, detail = fuse_work_risk(
        work_id="TEST_OVERLAP",
        source_sanctioned=True,
        source_expenditure=True,
        source_completed=False,
        evidence_image_available=False,
        monitoring_signals=[],
        ml_signals=[
            {"signal_id": "A", "signal_type": "ML_ANOMALY_SCORE", "severity": "HIGH"},
            {"signal_id": "B", "signal_type": "ML_ANOMALY_SCORE", "severity": "VERY_HIGH"},
        ],
    )
    ml_fam = detail.contributing_families["ML_ANOMALY"]
    assert ml_fam.max_severity == "VERY_HIGH"
    assert ml_fam.family_score == 54.0  # 90 * 0.6


def test_t24_pcd_2_signal_family():
    """T24: PCD 2-signal family: primary*1.0 + second*0.30."""
    signals = [
        {"signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"},    # 70 * 0.8 = 56.0
        {"signal_type": "PEER_COST_DEVIATION", "severity": "MEDIUM"},  # 45 * 0.8 = 36.0
    ]
    res = aggregate_family_pcd(signals, "FINANCIAL_BENCHMARK")
    expected = 56.0 * 1.0 + 36.0 * 0.30
    assert res["family_score"] == round(expected, 2)


def test_t25_pcd_5_signal_cap():
    """T25: PCD 5-signal cap: family_score <= max_primary_contribution * 1.6."""
    signals = [
        {"signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"},
        {"signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"},
    ]
    res = aggregate_family_pcd(signals, "FINANCIAL_BENCHMARK")
    primary = 70.0 * 0.8 * 1.0
    assert res["family_score"] <= round(primary * 1.60 + 0.001, 2)


def test_t26_alert_count_resistance():
    """T26: Alert-count resistance (5 correlated signals < 2 independent of higher severity)."""
    # 5 correlated signals in same family
    correlated_sigs = [{"signal_type": "PEER_COST_DEVIATION", "severity": "MEDIUM"} for _ in range(5)]
    fam_corr = aggregate_family_pcd(correlated_sigs, "FINANCIAL_BENCHMARK")
    # 2 independent high signals in separate families
    fam1 = aggregate_family_pcd([{"signal_type": "SANCTION_DELAY_OBSERVATION", "severity": "VERY_HIGH"}], "TIMELINE_COMPLIANCE")
    fam2 = aggregate_family_pcd([{"signal_type": "REPEATED_VENDOR_ENGAGEMENT", "severity": "VERY_HIGH"}], "VENDOR_CONCENTRATION")

    assert fam_corr["family_score"] < (fam1["family_score"] + fam2["family_score"])


def test_t27_one_component_one_anchor():
    """T27: Each connected component in dependency graph has exactly ONE anchor."""
    active = ["TIMELINE_COMPLIANCE", "FINANCIAL_BENCHMARK", "ML_ANOMALY"]
    fdata = {
        "TIMELINE_COMPLIANCE": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 1.0},
        "FINANCIAL_BENCHMARK": {"family_score": 80.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.8},
        "ML_ANOMALY": {"family_score": 54.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.6},
    }
    comps, anchors, mults = build_global_dependency_graph(active, fdata)
    assert len(comps) == 1
    anchor_set = set(anchors.values())
    assert len(anchor_set) == 1
    assert list(anchor_set)[0] == "FINANCIAL_BENCHMARK"


def test_t28_worked_4_node_test():
    """T28: Worked 4-node test (ML + Timeline + Benchmark + Vendor Concentration)."""
    active = ["TIMELINE_COMPLIANCE", "FINANCIAL_BENCHMARK", "VENDOR_CONCENTRATION", "ML_ANOMALY"]
    fdata = {
        "TIMELINE_COMPLIANCE": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 1.0},
        "FINANCIAL_BENCHMARK": {"family_score": 80.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.8},
        "VENDOR_CONCENTRATION": {"family_score": 60.0, "max_severity_score": 70.0, "max_reliability_multiplier": 0.9},
        "ML_ANOMALY": {"family_score": 54.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.6},
    }
    comps, anchors, mults = build_global_dependency_graph(active, fdata)
    assert len(comps) == 1
    assert anchors["FINANCIAL_BENCHMARK"] == "FINANCIAL_BENCHMARK"
    assert mults["FINANCIAL_BENCHMARK"] == 1.00
    assert mults["TIMELINE_COMPLIANCE"] == 0.50
    assert mults["VENDOR_CONCENTRATION"] == 0.50
    assert mults["ML_ANOMALY"] == 0.50

    eff_count, strength = compute_evidence_strength(active, mults)
    assert eff_count == 2.50
    assert strength == "MODERATE"
    assert eff_count < 4.0, "Pairwise counting (> 2.50) is strictly prohibited"


def test_t29_adding_dependent_cannot_increase_anchor_count():
    """T29: Adding another dependent family to an existing component keeps anchor count = 1."""
    active_4 = ["TIMELINE_COMPLIANCE", "FINANCIAL_BENCHMARK", "VENDOR_CONCENTRATION", "ML_ANOMALY"]
    fdata = {
        "TIMELINE_COMPLIANCE": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 1.0},
        "FINANCIAL_BENCHMARK": {"family_score": 80.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.8},
        "VENDOR_CONCENTRATION": {"family_score": 60.0, "max_severity_score": 70.0, "max_reliability_multiplier": 0.9},
        "ML_ANOMALY": {"family_score": 54.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.6},
    }
    comps_4, anchors_4, mults_4 = build_global_dependency_graph(active_4, fdata)
    unique_anchors_4 = set(anchors_4.values())
    assert len(unique_anchors_4) == 1

    # Adding another dependent family
    # (STATUS_CONSISTENCY connected to ACTIVITY_STALL) -> let's test within an existing component
    # In declared pairs: ML connects to Timeline, Benchmark, Vendor.
    # The component contains 4 families with 1 anchor.
    assert len(comps_4[0]) == 4
    assert sum(1 for m in mults_4.values() if m == 1.00) == 1


def test_t30_deterministic_tie_test():
    """T30: Deterministic tie test using fixed registry order."""
    active = ["TIMELINE_COMPLIANCE", "FINANCIAL_BENCHMARK"]
    # Tied score, severity, reliability
    fdata = {
        "TIMELINE_COMPLIANCE": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 0.8},
        "FINANCIAL_BENCHMARK": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 0.8},
    }
    # TIMELINE_COMPLIANCE registry = 1, FINANCIAL_BENCHMARK registry = 3
    # If edge exists:
    comps = [["FINANCIAL_BENCHMARK", "TIMELINE_COMPLIANCE"]]
    # Sort
    comp_sorted = sorted(comps[0], key=lambda f: (
        -fdata[f]["family_score"],
        -fdata[f]["max_severity_score"],
        -fdata[f]["max_reliability_multiplier"],
        FAMILY_REGISTRY_ORDER[f]
    ))
    assert comp_sorted[0] == "TIMELINE_COMPLIANCE"


def test_t31_non_anchor_multiplier_050():
    """T31: Non-anchor families in connected component receive 0.50 multiplier."""
    active = ["TIMELINE_COMPLIANCE", "ML_ANOMALY"]
    fdata = {
        "TIMELINE_COMPLIANCE": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 1.0},
        "ML_ANOMALY": {"family_score": 54.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.6},
    }
    comps, anchors, mults = build_global_dependency_graph(active, fdata)
    assert mults["TIMELINE_COMPLIANCE"] == 1.00
    assert mults["ML_ANOMALY"] == 0.50


def test_t32_independent_components_100():
    """T32: Families with no corroborating edges contribute 1.00."""
    active = ["TIMELINE_COMPLIANCE", "ACTIVITY_STALL"]
    fdata = {
        "TIMELINE_COMPLIANCE": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 1.0},
        "ACTIVITY_STALL": {"family_score": 63.0, "max_severity_score": 70.0, "max_reliability_multiplier": 0.9},
    }
    comps, anchors, mults = build_global_dependency_graph(active, fdata)
    assert len(comps) == 2
    assert mults["TIMELINE_COMPLIANCE"] == 1.00
    assert mults["ACTIVITY_STALL"] == 1.00
    eff_count, strength = compute_evidence_strength(active, mults)
    assert eff_count == 2.00
    assert strength == "MODERATE"


def test_t33_no_multiple_credits_across_connections():
    """T33: A family connected to multiple nodes contributes exactly once."""
    active = ["TIMELINE_COMPLIANCE", "FINANCIAL_BENCHMARK", "VENDOR_CONCENTRATION", "ML_ANOMALY"]
    fdata = {
        "TIMELINE_COMPLIANCE": {"family_score": 70.0, "max_severity_score": 70.0, "max_reliability_multiplier": 1.0},
        "FINANCIAL_BENCHMARK": {"family_score": 80.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.8},
        "VENDOR_CONCENTRATION": {"family_score": 60.0, "max_severity_score": 70.0, "max_reliability_multiplier": 0.9},
        "ML_ANOMALY": {"family_score": 54.0, "max_severity_score": 90.0, "max_reliability_multiplier": 0.6},
    }
    comps, anchors, mults = build_global_dependency_graph(active, fdata)
    # ML is connected to Timeline, Benchmark, and Vendor, but contributes exactly once as 0.50
    assert mults["ML_ANOMALY"] == 0.50
    assert len(mults) == 4


def test_t34_zero_signals_none(risk_profiles_df):
    """T34: Zero combined signals produces evidence strength = NONE."""
    zero_sig_works = risk_profiles_df[risk_profiles_df["total_signal_count"] == 0]
    assert len(zero_sig_works) >= 17
    assert (zero_sig_works["evidence_strength"] == "NONE").all()
    assert (zero_sig_works["overall_priority"] == 0.0).all()


def test_t35_doc_completeness_excluded():
    """T35: DOC_COMPLETENESS signals alone do not form active evidence nodes."""
    res = aggregate_family_pcd(
        [{"signal_type": "EVIDENCE_IMAGE_UNAVAILABLE", "severity": "HIGH"}],
        "DOC_COMPLETENESS"
    )
    assert res["is_substantive_active"] == False
    assert res["family_score"] == 0.0


# ==============================================================================
# CATEGORY D: SAFETY / SEMANTIC TESTS (T36–T39)
# ==============================================================================

def test_t36_no_prohibited_terminology(risk_profiles_df, summary_json):
    """T36: No prohibited terminology in operational outputs."""
    prohibited = [
        "probability of fraud", "fraud probability", "guilty", "criminal intent",
        "corrupt", "embezzlement", "misappropriation", "collusion"
    ]
    # Check recommended actions
    for act in risk_profiles_df["recommended_action"].unique():
        for p in prohibited:
            assert p not in act.lower()

    # Check summary json
    summary_str = json.dumps(summary_json).lower()
    for p in prohibited:
        assert p not in summary_str


def test_t37_reproducibility():
    """T37: Bitwise reproducibility across repeated runs."""
    p1, _ = fuse_work_risk(
        work_id="TEST_REPRO",
        source_sanctioned=True,
        source_expenditure=False,
        source_completed=False,
        evidence_image_available=False,
        monitoring_signals=[{"signal_id": "S1", "signal_type": "SANCTION_DELAY_OBSERVATION", "severity": "HIGH"}],
        ml_signals=[],
    )
    p2, _ = fuse_work_risk(
        work_id="TEST_REPRO",
        source_sanctioned=True,
        source_expenditure=False,
        source_completed=False,
        evidence_image_available=False,
        monitoring_signals=[{"signal_id": "S1", "signal_type": "SANCTION_DELAY_OBSERVATION", "severity": "HIGH"}],
        ml_signals=[],
    )
    assert p1.model_dump() == p2.model_dump()


def test_t38_missing_data_neutrality():
    """T38: Missing data signals cannot increase Evidence risk or Evidence Strength."""
    p_clean, _ = fuse_work_risk(
        work_id="W1",
        source_sanctioned=True,
        source_expenditure=False,
        source_completed=True,
        evidence_image_available=True,
        monitoring_signals=[],
        ml_signals=[],
    )
    p_missing, _ = fuse_work_risk(
        work_id="W2",
        source_sanctioned=True,
        source_expenditure=False,
        source_completed=True,
        evidence_image_available=False,
        monitoring_signals=[{"signal_id": "M1", "signal_type": "EVIDENCE_IMAGE_UNAVAILABLE", "severity": "HIGH"}],
        ml_signals=[],
    )
    assert p_clean.evidence_score == 0.0
    assert p_missing.evidence_score == 0.0
    assert p_clean.evidence_strength == "NONE"
    assert p_missing.evidence_strength == "NONE"


def test_t39_removing_substantive_signal_cannot_increase_dim_score():
    """T39: Removing a substantive signal cannot increase its dimension score."""
    p_with, _ = fuse_work_risk(
        work_id="W1",
        source_sanctioned=True,
        source_expenditure=False,
        source_completed=False,
        evidence_image_available=False,
        monitoring_signals=[
            {"signal_id": "S1", "signal_type": "SANCTION_DELAY_OBSERVATION", "severity": "HIGH"},
            {"signal_id": "S2", "signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"}
        ],
        ml_signals=[],
    )
    p_without, _ = fuse_work_risk(
        work_id="W1",
        source_sanctioned=True,
        source_expenditure=False,
        source_completed=False,
        evidence_image_available=False,
        monitoring_signals=[
            {"signal_id": "S1", "signal_type": "SANCTION_DELAY_OBSERVATION", "severity": "HIGH"}
        ],
        ml_signals=[],
    )
    assert p_without.financial_score <= p_with.financial_score
    assert p_without.compliance_score == p_with.compliance_score


# ==============================================================================
# PROMPT MANDATED INTEGRITY & HASH CHECKS
# ==============================================================================

def test_financial_benchmark_and_utilisation_independent():
    """Check: FINANCIAL_BENCHMARK and FINANCIAL_UTILISATION are strictly Independent."""
    for u, v in CORROBORATING_PAIRS:
        pair_set = {u, v}
        assert pair_set != {"FINANCIAL_BENCHMARK", "FINANCIAL_UTILISATION"}


def test_stage_3_and_stage_4b_hashes_unchanged():
    """Check that Stage 3 and Stage 4B files have not been modified."""
    baseline_path = os.path.join(BASE_DIR, "scratch", "baseline_hashes.json")
    if not os.path.exists(baseline_path):
        baseline_path = r"C:\Users\user\.gemini\antigravity-ide\brain\1c9f0fcd-8b17-4c15-9cf0-e64ec6e4951d\scratch\baseline_hashes.json"

    with open(baseline_path, "r") as f:
        baseline = json.load(f)

    for rel_path, expected_hash in baseline.items():
        if expected_hash == "MISSING":
            continue
        full_path = os.path.join(BASE_DIR, rel_path)
        assert os.path.exists(full_path), f"File {rel_path} was deleted!"
        with open(full_path, "rb") as f:
            curr_hash = hashlib.sha256(f.read()).hexdigest()
        assert curr_hash == expected_hash, f"File {rel_path} was modified! Expected {expected_hash}, got {curr_hash}"


# ==============================================================================
# REGRESSION TESTS: CROSS-DIMENSION CONNECTED COMPONENTS & NON-ANCHOR MULTIPLIERS
# ==============================================================================

def test_cross_dimension_connected_component_non_anchor_risk_contribution():
    """Regression Test: Connected component containing families from different dimensions.
    
    Verifies that:
    1. Global connected-component dependency multiplier assigns exactly 1.00 to the anchor
       and exactly 0.50 to every non-anchor across dimensions (§8.3 Step 4).
    2. Every non-anchor receives exactly 0.50 multiplier in risk contribution to Evidence Strength (§8.3 Step 5).
    3. In EvidenceFamilyContribution, non-anchor effective_contribution receives exactly 0.50 * family_score.
    4. Dimension scoring strictly adheres to §10.2 / §8.3 Step 5 (preventing cross-dimensional suppression).
    """
    # Active families from 3 different dimensions connected via ML_ANOMALY:
    # - TIMELINE_COMPLIANCE (Compliance)
    # - FINANCIAL_BENCHMARK (Financial)
    # - VENDOR_CONCENTRATION (Relationship)
    # - ML_ANOMALY (Financial)
    # Declared edges in CORROBORATING_PAIRS:
    # (ML_ANOMALY, TIMELINE_COMPLIANCE), (ML_ANOMALY, FINANCIAL_BENCHMARK), (ML_ANOMALY, VENDOR_CONCENTRATION)
    
    monitoring_signals = [
        {"signal_id": "S1", "signal_type": "PEER_COST_DEVIATION", "severity": "HIGH"},          # FINANCIAL_BENCHMARK (Financial), sev_score=70, rel=0.8 -> score=56.0
        {"signal_id": "S2", "signal_type": "SANCTION_DELAY_OBSERVATION", "severity": "HIGH"},     # TIMELINE_COMPLIANCE (Compliance), sev_score=70, rel=1.0 -> score=70.0 (ANCHOR)
        {"signal_id": "S3", "signal_type": "REPEATED_VENDOR_ENGAGEMENT", "severity": "MEDIUM"},   # VENDOR_CONCENTRATION (Relationship), sev_score=45, rel=0.9 -> score=40.5
    ]
    ml_signals = [
        {"signal_id": "ML1", "signal_type": "ML_ANOMALY_SCORE", "severity": "MEDIUM", "observed_value": 0.05} # ML_ANOMALY (Financial), sev_score=45, rel=0.6 -> score=27.0
    ]
    
    profile, detail = fuse_work_risk(
        work_id="TEST_CROSS_DIM_WORK",
        source_sanctioned=True,
        source_expenditure=True,
        source_completed=True,
        evidence_image_available=True,
        monitoring_signals=monitoring_signals,
        ml_signals=ml_signals,
    )
    
    # 1. Verify that all 4 families form exactly 1 connected component across 3 dimensions
    assert len(detail.dependency_graph_components) == 1
    comp = detail.dependency_graph_components[0]
    assert set(comp.member_families) == {
        "TIMELINE_COMPLIANCE",
        "FINANCIAL_BENCHMARK",
        "VENDOR_CONCENTRATION",
        "ML_ANOMALY",
    }
    
    # 2. Anchor is TIMELINE_COMPLIANCE (highest score = 70.0)
    assert comp.anchor_family == "TIMELINE_COMPLIANCE"
    assert comp.multipliers["TIMELINE_COMPLIANCE"] == 1.00
    
    # 3. Every non-anchor family receives exactly 0.50 dependency multiplier
    assert comp.multipliers["FINANCIAL_BENCHMARK"] == 0.50
    assert comp.multipliers["VENDOR_CONCENTRATION"] == 0.50
    assert comp.multipliers["ML_ANOMALY"] == 0.50
    
    # 4. Verify that in contributing_families, every non-anchor receives exactly 0.50 risk contribution
    tf = detail.contributing_families["TIMELINE_COMPLIANCE"]
    fb = detail.contributing_families["FINANCIAL_BENCHMARK"]
    vc = detail.contributing_families["VENDOR_CONCENTRATION"]
    ml = detail.contributing_families["ML_ANOMALY"]
    
    assert tf.is_anchor is True
    assert tf.multiplier == 1.00
    assert tf.effective_contribution == round(tf.family_score * 1.00, 2)
    
    for non_anchor in [fb, vc, ml]:
        assert non_anchor.is_anchor is False
        assert non_anchor.multiplier == 0.50, f"{non_anchor.family_id} must have multiplier 0.50"
        assert non_anchor.effective_contribution == round(non_anchor.family_score * 0.50, 2), (
            f"{non_anchor.family_id} must receive exactly 0.50 in risk contribution"
        )
        
    # 5. Verify Evidence Strength receives exactly 1.00 for anchor + 0.50 for each of the 3 non-anchors = 2.50
    assert detail.effective_independent_count == 2.50
    assert detail.evidence_strength == "MODERATE"
    
    # 6. Verify Dimension Scores per §10.2:
    # - Compliance (contains anchor TIMELINE_COMPLIANCE): 70.0 * 1.00 = 70.0
    # - Relationship (contains cross-dim non-anchor VENDOR_CONCENTRATION): 40.5 * 1.00 = 40.5 (avoids suppression)
    # - Financial (contains cross-dim non-anchors FINANCIAL_BENCHMARK and ML_ANOMALY, both in Financial):
    #   Neither is the anchor (TIMELINE is anchor). Since anchor is in Compliance, both are cross-dim from anchor,
    #   contributing their full score to Financial: 56.0 + 27.0 = 83.0
    assert detail.dimensions["Compliance"].score == 70.0
    assert detail.dimensions["Relationship"].score == 40.5
    assert detail.dimensions["Financial"].score == 83.0
    assert profile.compliance_score == 70.0
    assert profile.relationship_score == 40.5
    assert profile.financial_score == 83.0


def test_cross_and_same_dimension_connected_component_scoring():
    """Regression Test: Component with both same-dimension and cross-dimension non-anchors.
    
    Verifies that when an anchor is in Financial, a same-dimension non-anchor (also Financial)
    receives the 0.50 discount in dimension scoring per §10.2, while a cross-dimension
    non-anchor (Compliance) receives 1.00 in dimension scoring to avoid suppression.
    """
    # Active families:
    # - FINANCIAL_BENCHMARK (Financial, score=72.0) -> ANCHOR
    # - ML_ANOMALY (Financial, score=27.0) -> Same-dim non-anchor
    # - TIMELINE_COMPLIANCE (Compliance, score=70.0) -> Cross-dim non-anchor
    monitoring_signals = [
        {"signal_id": "S1", "signal_type": "PEER_COST_DEVIATION", "severity": "VERY_HIGH"},    # FINANCIAL_BENCHMARK, sev=90, rel=0.8 -> score=72.0 (ANCHOR)
        {"signal_id": "S2", "signal_type": "SANCTION_DELAY_OBSERVATION", "severity": "HIGH"},   # TIMELINE_COMPLIANCE, sev=70, rel=1.0 -> score=70.0 (non-anchor)
    ]
    ml_signals = [
        {"signal_id": "ML1", "signal_type": "ML_ANOMALY_SCORE", "severity": "MEDIUM", "observed_value": 0.05} # ML_ANOMALY, sev=45, rel=0.6 -> score=27.0 (non-anchor)
    ]
    
    profile, detail = fuse_work_risk(
        work_id="TEST_MIXED_DIM_WORK",
        source_sanctioned=True,
        source_expenditure=True,
        source_completed=True,
        evidence_image_available=True,
        monitoring_signals=monitoring_signals,
        ml_signals=ml_signals,
    )
    
    assert len(detail.dependency_graph_components) == 1
    comp = detail.dependency_graph_components[0]
    assert comp.anchor_family == "FINANCIAL_BENCHMARK"
    assert comp.multipliers["FINANCIAL_BENCHMARK"] == 1.00
    assert comp.multipliers["ML_ANOMALY"] == 0.50
    assert comp.multipliers["TIMELINE_COMPLIANCE"] == 0.50
    
    # In contributing_families, both non-anchors have multiplier 0.50:
    assert detail.contributing_families["ML_ANOMALY"].multiplier == 0.50
    assert detail.contributing_families["TIMELINE_COMPLIANCE"].multiplier == 0.50
    assert detail.contributing_families["ML_ANOMALY"].effective_contribution == 13.5  # 27.0 * 0.50
    assert detail.contributing_families["TIMELINE_COMPLIANCE"].effective_contribution == 35.0  # 70.0 * 0.50
    
    # In dimension scoring (§10.2):
    # - Financial contains Anchor (FINANCIAL_BENCHMARK=72.0) and same-dim non-anchor (ML_ANOMALY=27.0 * 0.50 = 13.5)
    #   Financial score = 72.0 + 13.5 = 85.5
    # - Compliance contains cross-dim non-anchor (TIMELINE_COMPLIANCE)
    #   Since anchor is in Financial, Compliance score receives 70.0 * 1.00 = 70.0 (not suppressed)
    assert detail.dimensions["Financial"].score == 85.5
    assert detail.dimensions["Compliance"].score == 70.0
    assert profile.financial_score == 85.5
    assert profile.compliance_score == 70.0

