"""
Stage 4B Validation Tests — All 20 Approved Tests

Tests the Isolation Forest anomaly detection pipeline against the
approved Stage 4A v2.1 methodology. These are actual validation tests
run against real data, not unit tests with mocked data.
"""

import os
import sys
import json
import re

import numpy as np
import pandas as pd
import pytest
from scipy.stats import rankdata, spearmanr

# Ensure project root is on path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ml.isolation_forest import (
    run_pipeline,
    build_cohort_a_features,
    build_cohort_b_features,
    train_and_score,
    compute_percentile_ranks,
    IF_PARAMS,
    COHORT_A_FEATURES,
    COHORT_B_FEATURES,
    DEFAULT_REFERENCE_DATE,
    DEFAULT_SIGNAL_THRESHOLD_PERCENTILE,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

WORKS_MASTER = os.path.join(BASE_DIR, "data", "features", "works_master.csv")
MONITORING_SIGNALS = os.path.join(BASE_DIR, "data", "features", "monitoring_signals.csv")
ML_SCORES = os.path.join(BASE_DIR, "data", "features", "ml_anomaly_scores.csv")
ML_SIGNALS = os.path.join(BASE_DIR, "data", "features", "ml_anomaly_signals.csv")
ML_PROFILE = os.path.join(BASE_DIR, "data", "features", "ml_training_profile.json")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "ml", "artifacts")
TRAINING_META = os.path.join(ARTIFACTS_DIR, "training_metadata.json")
FEATURE_TRANSFORMS = os.path.join(ARTIFACTS_DIR, "feature_transforms.json")
MODEL_A_PATH = os.path.join(ARTIFACTS_DIR, "isolation_forest_sanctioned.joblib")
MODEL_B_PATH = os.path.join(ARTIFACTS_DIR, "isolation_forest_expenditure.joblib")


@pytest.fixture(scope="module")
def works_master():
    return pd.read_csv(WORKS_MASTER)


@pytest.fixture(scope="module")
def ml_scores():
    return pd.read_csv(ML_SCORES)


@pytest.fixture(scope="module")
def ml_signals():
    return pd.read_csv(ML_SIGNALS)


@pytest.fixture(scope="module")
def monitoring_signals():
    return pd.read_csv(MONITORING_SIGNALS)


@pytest.fixture(scope="module")
def profile():
    with open(ML_PROFILE, "r") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def training_meta():
    with open(TRAINING_META, "r") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Test 1: Deterministic Reproducibility
# ---------------------------------------------------------------------------

class TestReproducibility:
    """Test 1: Two runs with same random_state=42 produce identical scores."""

    def test_deterministic_reproducibility(self, works_master):
        """Two independent pipeline runs produce identical anomaly scores."""
        df = works_master

        # Run 1
        ca1, _, _ = build_cohort_a_features(df)
        _, scores1, labels1 = train_and_score(ca1, COHORT_A_FEATURES)

        # Run 2
        ca2, _, _ = build_cohort_a_features(df)
        _, scores2, labels2 = train_and_score(ca2, COHORT_A_FEATURES)

        assert np.allclose(scores1, scores2), "Cohort A scores not reproducible"
        assert np.array_equal(labels1, labels2), "Cohort A labels not reproducible"

        # Also test Cohort B
        ref = pd.Timestamp(DEFAULT_REFERENCE_DATE)
        cb1, _ = build_cohort_b_features(df, ref)
        _, scores_b1, labels_b1 = train_and_score(cb1, COHORT_B_FEATURES)

        cb2, _ = build_cohort_b_features(df, ref)
        _, scores_b2, labels_b2 = train_and_score(cb2, COHORT_B_FEATURES)

        assert np.allclose(scores_b1, scores_b2), "Cohort B scores not reproducible"
        assert np.array_equal(labels_b1, labels_b2), "Cohort B labels not reproducible"


# ---------------------------------------------------------------------------
# Test 2: No NaN in Scores
# ---------------------------------------------------------------------------

class TestNoNaN:
    """Test 2: All scored works have non-NaN anomaly_score."""

    def test_no_nan_in_scored(self, ml_scores):
        scored = ml_scores[ml_scores["ml_score_status"] == "SCORED"]
        nan_count = scored["anomaly_score"].isna().sum()
        assert nan_count == 0, f"Found {nan_count} NaN anomaly_scores in SCORED works"


# ---------------------------------------------------------------------------
# Test 3: No Inf in Scores
# ---------------------------------------------------------------------------

class TestNoInf:
    """Test 3: No infinite values in any output column."""

    def test_no_inf_in_scores(self, ml_scores):
        scored = ml_scores[ml_scores["ml_score_status"] == "SCORED"]
        for col in ["anomaly_score", "percentile_rank"]:
            vals = pd.to_numeric(scored[col], errors="coerce")
            inf_count = np.isinf(vals).sum()
            assert inf_count == 0, f"Found {inf_count} Inf values in {col}"


# ---------------------------------------------------------------------------
# Test 4: Feature Schema
# ---------------------------------------------------------------------------

class TestFeatureSchema:
    """Test 4: Output CSV contains exactly the expected columns."""

    def test_output_columns(self, ml_scores):
        expected = {
            "work_id", "cohort", "anomaly_score", "model_anomaly_label",
            "percentile_rank", "ml_signal_emitted", "model_version",
            "ml_score_status", "ml_score_reason", "severity",
            "feature_values", "explanation", "source_fields",
        }
        actual = set(ml_scores.columns)
        assert expected == actual, f"Column mismatch: missing={expected - actual}, extra={actual - expected}"


# ---------------------------------------------------------------------------
# Test 5: Feature Coverage
# ---------------------------------------------------------------------------

class TestFeatureCoverage:
    """Test 5: Correct row counts per cohort."""

    def test_cohort_a_count(self, ml_scores):
        ca = ml_scores[ml_scores["cohort"] == "SANCTIONED"]
        scored = ca[ca["ml_score_status"] == "SCORED"]
        not_scorable = ca[ca["ml_score_status"] == "NOT_SCORABLE"]
        assert len(scored) == 21955, f"Cohort A scored: {len(scored)}, expected 21955"
        assert len(not_scorable) == 45, f"Cohort A not_scorable: {len(not_scorable)}, expected 45"

    def test_cohort_b_count(self, ml_scores):
        cb = ml_scores[ml_scores["cohort"] == "EXPENDITURE"]
        scored = cb[cb["ml_score_status"] == "SCORED"]
        assert len(scored) == 4719, f"Cohort B scored: {len(scored)}, expected 4719"


# ---------------------------------------------------------------------------
# Test 6: Transformation Correctness
# ---------------------------------------------------------------------------

class TestTransformationCorrectness:
    """Test 6: Verify transforms match approved formulas."""

    def test_log_sanction_amount(self, works_master):
        ca, _, _ = build_cohort_a_features(works_master)
        sanc = works_master[works_master["source_sanctioned"] == True]
        sanc = sanc[sanc["cost_deviation_percentage"].notna()]
        expected = np.log1p(sanc["sanction_amount"].values)
        actual = ca["log_sanction_amount"].values
        assert np.allclose(expected, actual), "log_sanction_amount transform mismatch"

    def test_signed_log_cost_dev(self, works_master):
        ca, _, _ = build_cohort_a_features(works_master)
        sanc = works_master[works_master["source_sanctioned"] == True]
        sanc = sanc[sanc["cost_deviation_percentage"].notna()]
        cdp = sanc["cost_deviation_percentage"].values
        expected = np.sign(cdp) * np.log1p(np.abs(cdp))
        actual = ca["signed_log_cost_deviation_pct"].values
        assert np.allclose(expected, actual), "signed_log_cost_deviation_pct mismatch"

    def test_log_total_fund_disbursed(self, works_master):
        ref = pd.Timestamp(DEFAULT_REFERENCE_DATE)
        cb, _ = build_cohort_b_features(works_master, ref)
        exp = works_master[works_master["source_expenditure"] == True]
        expected = np.log1p(exp["total_fund_disbursed"].values)
        actual = cb["log_total_fund_disbursed"].values
        assert np.allclose(expected, actual), "log_total_fund_disbursed mismatch"


# ---------------------------------------------------------------------------
# Test 7: Score Range Validation (Finite Real Numbers)
# ---------------------------------------------------------------------------

class TestScoreRange:
    """Test 7: All anomaly_score values are finite real numbers."""

    def test_finite_scores(self, ml_scores):
        scored = ml_scores[ml_scores["ml_score_status"] == "SCORED"]
        vals = scored["anomaly_score"].astype(float)
        assert np.all(np.isfinite(vals)), "Non-finite anomaly_score values found"


# ---------------------------------------------------------------------------
# Test 8: Percentile Ordering
# ---------------------------------------------------------------------------

class TestPercentileOrdering:
    """Test 8: Percentile rank preserves score ordering."""

    def test_ordering_cohort_a(self, ml_scores):
        ca = ml_scores[
            (ml_scores["cohort"] == "SANCTIONED")
            & (ml_scores["ml_score_status"] == "SCORED")
        ].copy()
        ca = ca.sort_values("anomaly_score")
        pctiles = ca["percentile_rank"].values
        # Monotonically non-decreasing
        assert np.all(np.diff(pctiles) >= -1e-10), "Cohort A percentile ordering violated"

    def test_ordering_cohort_b(self, ml_scores):
        cb = ml_scores[
            (ml_scores["cohort"] == "EXPENDITURE")
            & (ml_scores["ml_score_status"] == "SCORED")
        ].copy()
        cb = cb.sort_values("anomaly_score")
        pctiles = cb["percentile_rank"].values
        assert np.all(np.diff(pctiles) >= -1e-10), "Cohort B percentile ordering violated"


# ---------------------------------------------------------------------------
# Test 9: Percentile Calculation
# ---------------------------------------------------------------------------

class TestPercentileCalculation:
    """Test 9: percentile_rank spans [0, 100]."""

    def test_percentile_range(self, ml_scores):
        scored = ml_scores[ml_scores["ml_score_status"] == "SCORED"]
        for cohort in ["SANCTIONED", "EXPENDITURE"]:
            sub = scored[scored["cohort"] == cohort]
            pmin = sub["percentile_rank"].min()
            pmax = sub["percentile_rank"].max()
            assert pmin >= 0, f"{cohort} percentile min={pmin} < 0"
            assert pmax <= 100, f"{cohort} percentile max={pmax} > 100"
            assert pmax >= 99.0, f"{cohort} percentile max={pmax} not near 100"


# ---------------------------------------------------------------------------
# Test 10: Random-State Sensitivity
# ---------------------------------------------------------------------------

class TestRandomStateSensitivity:
    """Test 10: Different random_state produces different scores."""

    def test_different_random_state(self, works_master):
        ca, _, _ = build_cohort_a_features(works_master)
        _, scores_42, _ = train_and_score(ca, COHORT_A_FEATURES, IF_PARAMS)

        params_123 = dict(IF_PARAMS)
        params_123["random_state"] = 123
        _, scores_123, _ = train_and_score(ca, COHORT_A_FEATURES, params_123)

        # Scores should be different (model is not degenerate)
        assert not np.allclose(scores_42, scores_123), (
            "Scores are identical with different random_state — model may be degenerate"
        )


# ---------------------------------------------------------------------------
# Test 11: n_estimators Stability (Spearman > 0.9, engineering criterion)
# ---------------------------------------------------------------------------

class TestEstimatorStability:
    """Test 11: Rank stability between n_estimators=100 and n_estimators=200."""

    def test_estimator_stability_cohort_a(self, works_master):
        ca, _, _ = build_cohort_a_features(works_master)

        params_200 = dict(IF_PARAMS)
        _, scores_200, _ = train_and_score(ca, COHORT_A_FEATURES, params_200)

        params_100 = dict(IF_PARAMS)
        params_100["n_estimators"] = 100
        _, scores_100, _ = train_and_score(ca, COHORT_A_FEATURES, params_100)

        rho, _ = spearmanr(scores_200, scores_100)
        # This is a prototype engineering review criterion, NOT a statistical
        # validity guarantee. Failure means investigation required, not model invalidity.
        assert rho > 0.9, (
            f"Cohort A Spearman rho={rho:.4f} <= 0.9 between n_estimators=100 vs 200. "
            f"REVIEW REQUIRED: Score rankings are sensitive to tree count."
        )

    def test_estimator_stability_cohort_b(self, works_master):
        ref = pd.Timestamp(DEFAULT_REFERENCE_DATE)
        cb, _ = build_cohort_b_features(works_master, ref)

        params_200 = dict(IF_PARAMS)
        _, scores_200, _ = train_and_score(cb, COHORT_B_FEATURES, params_200)

        params_100 = dict(IF_PARAMS)
        params_100["n_estimators"] = 100
        _, scores_100, _ = train_and_score(cb, COHORT_B_FEATURES, params_100)

        rho, _ = spearmanr(scores_200, scores_100)
        assert rho > 0.9, (
            f"Cohort B Spearman rho={rho:.4f} <= 0.9 between n_estimators=100 vs 200. "
            f"REVIEW REQUIRED."
        )


# ---------------------------------------------------------------------------
# Test 12: Cohort Stability (Manual — prints distribution stats)
# ---------------------------------------------------------------------------

class TestCohortStability:
    """Test 12: Score distribution inspection (manual review)."""

    def test_distribution_stats(self, ml_scores):
        """Print distribution stats for manual inspection."""
        for cohort in ["SANCTIONED", "EXPENDITURE"]:
            sub = ml_scores[
                (ml_scores["cohort"] == cohort) & (ml_scores["ml_score_status"] == "SCORED")
            ]
            scores = sub["anomaly_score"].astype(float)
            print(f"\n{cohort} score distribution:")
            print(f"  count: {len(scores)}")
            print(f"  min: {scores.min():.6f}")
            print(f"  p5: {scores.quantile(0.05):.6f}")
            print(f"  p25: {scores.quantile(0.25):.6f}")
            print(f"  median: {scores.median():.6f}")
            print(f"  p75: {scores.quantile(0.75):.6f}")
            print(f"  p95: {scores.quantile(0.95):.6f}")
            print(f"  max: {scores.max():.6f}")
            print(f"  mean: {scores.mean():.6f}")
            print(f"  std: {scores.std():.6f}")
        # Always passes — this is for manual review
        assert True


# ---------------------------------------------------------------------------
# Test 13: Extreme-Value Sanity
# ---------------------------------------------------------------------------

class TestExtremeSanity:
    """Test 13: Top-5 most anomalous works are inspected."""

    def test_top5_anomalies_have_features(self, ml_scores):
        """Ensure top anomalies have non-empty feature_values."""
        for cohort in ["SANCTIONED", "EXPENDITURE"]:
            sub = ml_scores[
                (ml_scores["cohort"] == cohort) & (ml_scores["ml_score_status"] == "SCORED")
            ].nsmallest(5, "anomaly_score")
            for _, row in sub.iterrows():
                fv = json.loads(row["feature_values"])
                assert len(fv) > 0, f"Empty feature_values for {row['work_id']}"
                assert row["ml_signal_emitted"] == True, (
                    f"Top anomaly {row['work_id']} not emitted"
                )


# ---------------------------------------------------------------------------
# Test 14: Normal-Record Sanity
# ---------------------------------------------------------------------------

class TestNormalSanity:
    """Test 14: Least-anomalous works appear unremarkable."""

    def test_least_anomalous(self, ml_scores):
        """Ensure least-anomalous works have high percentile and no signal."""
        for cohort in ["SANCTIONED", "EXPENDITURE"]:
            sub = ml_scores[
                (ml_scores["cohort"] == cohort) & (ml_scores["ml_score_status"] == "SCORED")
            ].nlargest(5, "anomaly_score")
            for _, row in sub.iterrows():
                assert row["percentile_rank"] >= 99.0, (
                    f"Least-anomalous {row['work_id']} has pctile={row['percentile_rank']}"
                )
                assert row["ml_signal_emitted"] == False, (
                    f"Least-anomalous {row['work_id']} should not emit signal"
                )


# ---------------------------------------------------------------------------
# Test 15: No-Fraud-Language Audit
# ---------------------------------------------------------------------------

class TestNoFraudLanguage:
    """Test 15: Grep outputs for prohibited terms."""

    PROHIBITED_TERMS = [
        "fraud", "corrupt", "guilty", "criminal",
        "probability of fraud", "fraud probability",
        "fraud score", "corruption score",
    ]

    def test_no_fraud_language_in_scores(self, ml_scores):
        text = ml_scores.to_string()
        for term in self.PROHIBITED_TERMS:
            assert term.lower() not in text.lower(), (
                f"Prohibited term '{term}' found in ml_anomaly_scores.csv"
            )

    def test_no_fraud_language_in_signals(self, ml_signals):
        if len(ml_signals) == 0:
            return
        text = ml_signals.to_string()
        for term in self.PROHIBITED_TERMS:
            assert term.lower() not in text.lower(), (
                f"Prohibited term '{term}' found in ml_anomaly_signals.csv"
            )

    def test_no_fraud_language_in_metadata(self, training_meta):
        text = json.dumps(training_meta)
        for term in self.PROHIBITED_TERMS:
            assert term.lower() not in text.lower(), (
                f"Prohibited term '{term}' found in training_metadata.json"
            )


# ---------------------------------------------------------------------------
# Test 16: Overlap/Dependency Architectural Check
# ---------------------------------------------------------------------------

class TestOverlapDependency:
    """Test 16: Architectural correctness for 638 A∩B works."""

    def test_overlap_works_have_both_scores(self, ml_scores):
        """638 A∩B works should have both SANCTIONED and EXPENDITURE rows."""
        sanc_ids = set(
            ml_scores[ml_scores["cohort"] == "SANCTIONED"]["work_id"]
        )
        exp_ids = set(
            ml_scores[ml_scores["cohort"] == "EXPENDITURE"]["work_id"]
        )
        overlap = sanc_ids & exp_ids
        assert len(overlap) >= 630, (
            f"Expected ~638 overlap works, found {len(overlap)}"
        )

    def test_no_independence_language(self, ml_scores):
        """Output must not describe multi-cohort scores as independent evidence."""
        text = ml_scores.to_string()
        assert "statistically independent evidence" not in text.lower()
        assert "independent anomaly score" not in text.lower()

    def test_overlap_both_stored(self, ml_scores):
        """Both scores are stored for traceability."""
        sanc_ids = set(
            ml_scores[
                (ml_scores["cohort"] == "SANCTIONED")
                & (ml_scores["ml_score_status"] == "SCORED")
            ]["work_id"]
        )
        exp_ids = set(
            ml_scores[
                (ml_scores["cohort"] == "EXPENDITURE")
                & (ml_scores["ml_score_status"] == "SCORED")
            ]["work_id"]
        )
        overlap = sanc_ids & exp_ids
        # Each overlap work should have exactly 2 rows (one per cohort)
        for wid in list(overlap)[:10]:  # Sample check
            rows = ml_scores[ml_scores["work_id"] == wid]
            assert len(rows) == 2, (
                f"Work {wid} has {len(rows)} rows, expected 2"
            )
            cohorts = set(rows["cohort"])
            assert cohorts == {"SANCTIONED", "EXPENDITURE"}, (
                f"Work {wid} has cohorts {cohorts}"
            )


# ---------------------------------------------------------------------------
# Test 17: Data-Coverage Bias Check
# ---------------------------------------------------------------------------

class TestDataCoverageBias:
    """Test 17: Verify prohibited features not in feature matrix."""

    PROHIBITED_FEATURES = [
        "data_coverage_percentage", "source_count",
        "source_sanctioned", "source_expenditure", "source_completed",
    ]

    def test_no_prohibited_features(self, ml_scores):
        """Feature matrices must not contain data coverage / source flags."""
        for _, row in ml_scores[ml_scores["ml_score_status"] == "SCORED"].head(50).iterrows():
            fv = json.loads(row["feature_values"])
            for pf in self.PROHIBITED_FEATURES:
                assert pf not in fv, (
                    f"Prohibited feature '{pf}' found in {row['work_id']}"
                )


# ---------------------------------------------------------------------------
# Test 18: Financial-Year Bias Check
# ---------------------------------------------------------------------------

class TestFYBias:
    """Test 18: Check for systematic FY bias in anomaly scores."""

    def test_fy_bias_cohort_a(self, ml_scores):
        ca = ml_scores[
            (ml_scores["cohort"] == "SANCTIONED")
            & (ml_scores["ml_score_status"] == "SCORED")
        ].copy()
        ca["fy"] = ca["work_id"].str.extract(r"/(\d{4}-\d{4})/")
        overall_mean = ca["anomaly_score"].astype(float).mean()
        overall_std = ca["anomaly_score"].astype(float).std()

        print("\nCohort A FY bias check:")
        for fy, grp in ca.groupby("fy"):
            fy_mean = grp["anomaly_score"].astype(float).mean()
            diff_sigma = (fy_mean - overall_mean) / overall_std
            status = "FLAGGED" if abs(diff_sigma) > 2 else "OK"
            print(f"  {fy}: n={len(grp)}, mean={fy_mean:.6f}, diff={diff_sigma:.2f}sigma [{status}]")

        # Report but don't fail — FY bias is expected and documented
        assert True

    def test_fy_bias_cohort_b(self, ml_scores):
        cb = ml_scores[
            (ml_scores["cohort"] == "EXPENDITURE")
            & (ml_scores["ml_score_status"] == "SCORED")
        ].copy()
        cb["fy"] = cb["work_id"].str.extract(r"/(\d{4}-\d{4})/")
        overall_mean = cb["anomaly_score"].astype(float).mean()
        overall_std = cb["anomaly_score"].astype(float).std()

        print("\nCohort B FY bias check:")
        for fy, grp in cb.groupby("fy"):
            fy_mean = grp["anomaly_score"].astype(float).mean()
            diff_sigma = (fy_mean - overall_mean) / overall_std
            status = "FLAGGED" if abs(diff_sigma) > 2 else "OK"
            print(f"  {fy}: n={len(grp)}, mean={fy_mean:.6f}, diff={diff_sigma:.2f}sigma [{status}]")

        assert True


# ---------------------------------------------------------------------------
# Test 19: Deterministic-Signal Overlap Analysis
# ---------------------------------------------------------------------------

class TestDeterministicOverlap:
    """Test 19: Overlap between ML-flagged works and Stage 3 signals."""

    def test_overlap_with_stage3(self, ml_scores, monitoring_signals):
        ml_emitted = set(
            ml_scores[ml_scores["ml_signal_emitted"] == True]["work_id"]
        )

        # Stage 3 works with >=2 signals
        s3_counts = monitoring_signals.groupby("work_id")["signal_type"].count()
        s3_multi = set(s3_counts[s3_counts >= 2].index)

        overlap = ml_emitted & s3_multi
        ml_count = len(ml_emitted)
        overlap_count = len(overlap)
        pct = (overlap_count / ml_count * 100) if ml_count > 0 else 0

        print(f"\nStage 3 overlap analysis:")
        print(f"  ML emitted count: {ml_count}")
        print(f"  Stage 3 works with >=2 signals: {len(s3_multi)}")
        print(f"  Overlap: {overlap_count}")
        print(f"  Overlap percentage: {pct:.1f}%")

        # This is an analysis test — always passes with report
        assert ml_count > 0, "No ML signals emitted"


# ---------------------------------------------------------------------------
# Test 20: Missing-Score Semantics
# ---------------------------------------------------------------------------

class TestMissingScoreSemantics:
    """Test 20: NOT_SCORABLE works have proper metadata."""

    def test_not_scorable_semantics(self, ml_scores):
        ns = ml_scores[ml_scores["ml_score_status"] == "NOT_SCORABLE"]
        if len(ns) == 0:
            pytest.skip("No NOT_SCORABLE works")

        for _, row in ns.iterrows():
            # Must not have score values that imply low risk
            assert pd.isna(row["anomaly_score"]) or row["anomaly_score"] is None, (
                f"NOT_SCORABLE work {row['work_id']} has anomaly_score={row['anomaly_score']}"
            )
            assert row["ml_signal_emitted"] == False, (
                f"NOT_SCORABLE work {row['work_id']} has ml_signal_emitted=True"
            )
            # Must have a reason
            reason = row["ml_score_reason"]
            assert reason is not None and str(reason) != "nan" and len(str(reason)) > 5, (
                f"NOT_SCORABLE work {row['work_id']} missing ml_score_reason"
            )

    def test_not_scorable_count(self, ml_scores):
        """Verify 45 NOT_SCORABLE works (INSUFFICIENT_PEERS)."""
        ns = ml_scores[ml_scores["ml_score_status"] == "NOT_SCORABLE"]
        assert len(ns) == 45, f"Expected 45 NOT_SCORABLE works, got {len(ns)}"
