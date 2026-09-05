"""
Isolation Forest anomaly detection pipeline for MPLADS Risk Intelligence Platform.

Stage 4B Implementation — Approved Methodology v2.1

This module implements a cohort-stratified Isolation Forest approach with exactly
two models (Cohort A: Sanctioned, Cohort B: Expenditure) to detect statistically
unusual work patterns. It is NOT a fraud classifier and must never be presented
as one.

Architecture:
    - Cohort A (SANCTIONED): 3 features on ~21,955 sanctioned works
    - Cohort B (EXPENDITURE): 4 features on 4,719 expenditure works
    - 638 overlapping works receive scores from both cohorts
    - Cohort C: explicitly excluded per approved methodology
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import joblib
import sklearn
from sklearn.ensemble import IsolationForest

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_REFERENCE_DATE = "2026-09-04"

IF_PARAMS = {
    "n_estimators": 200,
    "contamination": "auto",
    "max_samples": "auto",
    "max_features": 1.0,
    "random_state": 42,
    "n_jobs": -1,
}

DEFAULT_SIGNAL_THRESHOLD_PERCENTILE = 10

COHORT_A_FEATURES = [
    "log_sanction_amount",
    "sanction_delay_days",
    "signed_log_cost_deviation_pct",
]

COHORT_B_FEATURES = [
    "log_total_fund_disbursed",
    "log_payment_record_count",
    "log_vendor_work_count",
    "last_expenditure_age_days",
]

SEVERITY_MAP = [
    (1.0, "VERY_HIGH"),
    (5.0, "HIGH"),
    (10.0, "MEDIUM"),
]


# ---------------------------------------------------------------------------
# Feature Construction
# ---------------------------------------------------------------------------

def build_cohort_a_features(
    df: pd.DataFrame,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build feature matrix for Cohort A (Sanctioned works).

    Returns:
        eligible: DataFrame with canonical_work_id and transformed features
        not_scorable: DataFrame of works excluded (INSUFFICIENT_PEERS)
        raw_values: DataFrame with original source values for eligible works
    """
    sanc = df[df["source_sanctioned"] == True].copy()

    # Identify not-scorable works (missing cost_deviation_percentage)
    missing_mask = sanc["cost_deviation_percentage"].isna()
    not_scorable = sanc[missing_mask][["canonical_work_id"]].copy()
    not_scorable["ml_score_reason"] = (
        "Insufficient peer group data (N<5) for cost deviation feature"
    )

    eligible = sanc[~missing_mask].copy()

    # Store raw values for explainability
    raw_values = eligible[
        ["canonical_work_id", "sanction_amount", "sanction_delay_days",
         "cost_deviation_percentage"]
    ].copy()

    # Apply approved transformations
    eligible["log_sanction_amount"] = np.log1p(eligible["sanction_amount"])
    eligible["signed_log_cost_deviation_pct"] = (
        np.sign(eligible["cost_deviation_percentage"])
        * np.log1p(np.abs(eligible["cost_deviation_percentage"]))
    )

    feature_matrix = eligible[
        ["canonical_work_id"] + COHORT_A_FEATURES
    ].copy()

    return feature_matrix, not_scorable, raw_values


def build_cohort_b_features(
    df: pd.DataFrame, reference_date: pd.Timestamp,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Build feature matrix for Cohort B (Expenditure works).

    Returns:
        eligible: DataFrame with canonical_work_id and transformed features
        raw_values: DataFrame with original source values for eligible works
    """
    exp = df[df["source_expenditure"] == True].copy()

    # Derive last_expenditure_age_days at runtime
    exp["last_expenditure_age_days"] = (
        reference_date - pd.to_datetime(exp["last_expenditure_date"])
    ).dt.days

    # Store raw values for explainability
    raw_values = exp[
        ["canonical_work_id", "total_fund_disbursed", "payment_record_count",
         "vendor_work_count", "last_expenditure_date", "last_expenditure_age_days"]
    ].copy()

    # Apply approved transformations
    exp["log_total_fund_disbursed"] = np.log1p(exp["total_fund_disbursed"])
    exp["log_payment_record_count"] = np.log1p(exp["payment_record_count"])
    exp["log_vendor_work_count"] = np.log1p(exp["vendor_work_count"])

    feature_matrix = exp[
        ["canonical_work_id"] + COHORT_B_FEATURES
    ].copy()

    return feature_matrix, raw_values


# ---------------------------------------------------------------------------
# Model Training & Scoring
# ---------------------------------------------------------------------------

def train_and_score(
    feature_matrix: pd.DataFrame,
    feature_columns: List[str],
    if_params: Optional[Dict] = None,
) -> Tuple[IsolationForest, np.ndarray, np.ndarray]:
    """Train Isolation Forest and return model + scores.

    Args:
        feature_matrix: DataFrame with canonical_work_id + features
        feature_columns: Ordered list of feature column names
        if_params: IsolationForest parameters (defaults to IF_PARAMS)

    Returns:
        model: Trained IsolationForest
        anomaly_scores: Raw decision_function output (more negative = more anomalous)
        model_labels: Native predict() output (-1 = anomaly, 1 = normal)
    """
    params = if_params or IF_PARAMS
    X = feature_matrix[feature_columns].values

    model = IsolationForest(**params)
    model.fit(X)

    anomaly_scores = model.decision_function(X)
    model_labels = model.predict(X)

    return model, anomaly_scores, model_labels


def compute_percentile_ranks(anomaly_scores: np.ndarray) -> np.ndarray:
    """Compute percentile rank for each score within its cohort.

    Convention:
        0 = most anomalous (lowest anomaly_score)
        100 = least anomalous (highest anomaly_score)
    """
    from scipy.stats import rankdata
    ranks = rankdata(anomaly_scores, method="average")
    # Convert to percentile: rank / n * 100
    n = len(anomaly_scores)
    percentiles = (ranks - 1) / (n - 1) * 100 if n > 1 else np.full(n, 50.0)
    return percentiles


def determine_severity(percentile_rank: float) -> Optional[str]:
    """Map percentile rank to severity level. Returns None if no signal emitted."""
    for threshold, severity in SEVERITY_MAP:
        if percentile_rank <= threshold:
            return severity
    return None


# ---------------------------------------------------------------------------
# Explanation Generation
# ---------------------------------------------------------------------------

def generate_explanation(
    cohort_name: str,
    cohort_size: int,
    percentile_rank: float,
    feature_values: Dict[str, float],
) -> str:
    """Generate a descriptive, non-causal explanation for an ML anomaly signal."""
    feature_str = ", ".join(
        f"{k}={v:.4f}" for k, v in feature_values.items()
    )
    return (
        f"This work's {cohort_name.lower()} pattern is statistically unusual "
        f"compared to {cohort_size:,} {cohort_name.lower()} works in the dataset. "
        f"Cohort: {cohort_name.upper()}. "
        f"Features used: [{feature_str}]. "
        f"Percentile: {percentile_rank:.1f} (bottom {percentile_rank:.1f}% of cohort). "
        f"This is a statistical observation, not a determination of cause or intent."
    )


# ---------------------------------------------------------------------------
# Signal Emission
# ---------------------------------------------------------------------------

def build_monitoring_signals(
    scores_df: pd.DataFrame,
    signal_threshold_percentile: float = DEFAULT_SIGNAL_THRESHOLD_PERCENTILE,
) -> pd.DataFrame:
    """Build MonitoringSignal records for works where ml_signal_emitted == True.

    Returns DataFrame matching the approved MonitoringSignal schema.
    """
    emitted = scores_df[scores_df["ml_signal_emitted"] == True].copy()
    if emitted.empty:
        return pd.DataFrame(columns=[
            "signal_id", "work_id", "signal_type", "category", "severity",
            "observed_value", "benchmark_value", "threshold", "explanation",
            "source_fields", "provenance",
        ])

    signals = []
    for _, row in emitted.iterrows():
        cohort_upper = row["cohort"].upper()
        signal = {
            "signal_id": f"ML_ANOMALY_{cohort_upper}_{row['work_id']}",
            "work_id": row["work_id"],
            "signal_type": "ML_ANOMALY_SCORE",
            "category": "ML_UNSUPERVISED",
            "severity": row["severity"],
            "observed_value": row["anomaly_score"],
            "benchmark_value": None,
            "threshold": f"signal_threshold_percentile={int(signal_threshold_percentile)}",
            "explanation": row["explanation"],
            "source_fields": row["source_fields"],
            "provenance": "DERIVED_FEATURE",
        }
        signals.append(signal)

    return pd.DataFrame(signals)


# ---------------------------------------------------------------------------
# Metadata
# ---------------------------------------------------------------------------

def build_training_metadata(
    cohort_a_count: int,
    cohort_b_count: int,
    reference_date: str,
    signal_threshold_percentile: float,
    if_params: Dict,
    model_version: str = "isolation_forest_v1",
) -> Dict:
    """Build the training_metadata.json content."""
    return {
        "model_type": "IsolationForest",
        "model_version": model_version,
        "scikit_learn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "reference_date": reference_date,
        "signal_emission_threshold_percentile": signal_threshold_percentile,
        "training_timestamp": datetime.utcnow().isoformat() + "Z",
        "global_parameters": {
            "n_estimators": if_params["n_estimators"],
            "contamination": str(if_params["contamination"]),
            "max_samples": str(if_params["max_samples"]),
            "max_features": if_params["max_features"],
            "random_state": if_params["random_state"],
            "n_jobs": if_params["n_jobs"],
        },
        "cohorts": {
            "sanctioned": {
                "n_samples": cohort_a_count,
                "n_features": len(COHORT_A_FEATURES),
                "features": COHORT_A_FEATURES,
                "transforms": {
                    "log_sanction_amount": "log1p(sanction_amount)",
                    "sanction_delay_days": "no transform (raw value)",
                    "signed_log_cost_deviation_pct": (
                        "sign(cost_deviation_percentage) "
                        "* log1p(abs(cost_deviation_percentage))"
                    ),
                },
            },
            "expenditure": {
                "n_samples": cohort_b_count,
                "n_features": len(COHORT_B_FEATURES),
                "features": COHORT_B_FEATURES,
                "transforms": {
                    "log_total_fund_disbursed": "log1p(total_fund_disbursed)",
                    "log_payment_record_count": "log1p(payment_record_count)",
                    "log_vendor_work_count": "log1p(vendor_work_count)",
                    "last_expenditure_age_days": (
                        f"(REFERENCE_DATE - last_expenditure_date).days "
                        f"[REFERENCE_DATE={reference_date}]"
                    ),
                },
            },
        },
    }


def build_feature_transforms_json() -> Dict:
    """Build the feature_transforms.json content."""
    return {
        "cohort_a_sanctioned": {
            "features": [
                {
                    "output_name": "log_sanction_amount",
                    "source_column": "sanction_amount",
                    "transform": "log1p",
                    "formula": "numpy.log1p(sanction_amount)",
                },
                {
                    "output_name": "sanction_delay_days",
                    "source_column": "sanction_delay_days",
                    "transform": "none",
                    "formula": "sanction_delay_days (raw value, no transform)",
                },
                {
                    "output_name": "signed_log_cost_deviation_pct",
                    "source_column": "cost_deviation_percentage",
                    "transform": "signed_log",
                    "formula": (
                        "sign(cost_deviation_percentage) "
                        "* log1p(abs(cost_deviation_percentage))"
                    ),
                },
            ],
        },
        "cohort_b_expenditure": {
            "features": [
                {
                    "output_name": "log_total_fund_disbursed",
                    "source_column": "total_fund_disbursed",
                    "transform": "log1p",
                    "formula": "numpy.log1p(total_fund_disbursed)",
                },
                {
                    "output_name": "log_payment_record_count",
                    "source_column": "payment_record_count",
                    "transform": "log1p",
                    "formula": "numpy.log1p(payment_record_count)",
                },
                {
                    "output_name": "log_vendor_work_count",
                    "source_column": "vendor_work_count",
                    "transform": "log1p",
                    "formula": "numpy.log1p(vendor_work_count)",
                },
                {
                    "output_name": "last_expenditure_age_days",
                    "source_column": "last_expenditure_date",
                    "transform": "date_diff",
                    "formula": "(REFERENCE_DATE - last_expenditure_date).days",
                    "note": "Derived at runtime using configurable REFERENCE_DATE",
                },
            ],
        },
    }


# ---------------------------------------------------------------------------
# Main Pipeline
# ---------------------------------------------------------------------------

def run_pipeline(
    works_master_path: str,
    output_dir: str,
    artifacts_dir: str,
    reference_date_str: str = DEFAULT_REFERENCE_DATE,
    signal_threshold_percentile: float = DEFAULT_SIGNAL_THRESHOLD_PERCENTILE,
    if_params: Optional[Dict] = None,
    model_version: str = "isolation_forest_v1",
) -> Dict:
    """Execute the full Isolation Forest pipeline.

    Args:
        works_master_path: Path to works_master.csv (read-only)
        output_dir: Path to data/features/ for output files
        artifacts_dir: Path to ml/artifacts/ for model persistence
        reference_date_str: Configurable reference date (YYYY-MM-DD)
        signal_threshold_percentile: Platform signal emission threshold
        if_params: Override IF parameters (defaults to approved IF_PARAMS)
        model_version: Version string for model artifacts

    Returns:
        Dictionary with pipeline results and profile data
    """
    params = if_params or IF_PARAMS
    reference_date = pd.Timestamp(reference_date_str)

    logger.info("Loading works_master.csv from %s", works_master_path)
    df = pd.read_csv(works_master_path)
    logger.info("Loaded %d works", len(df))

    # Ensure output directories exist
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(artifacts_dir, exist_ok=True)

    # -----------------------------------------------------------------------
    # Cohort A: Sanctioned Works
    # -----------------------------------------------------------------------
    logger.info("Building Cohort A (Sanctioned) feature matrix...")
    ca_features, ca_not_scorable, ca_raw = build_cohort_a_features(df)
    logger.info(
        "Cohort A: %d eligible, %d not scorable",
        len(ca_features), len(ca_not_scorable),
    )

    logger.info("Training Cohort A Isolation Forest...")
    ca_model, ca_scores, ca_labels = train_and_score(
        ca_features, COHORT_A_FEATURES, params,
    )
    ca_percentiles = compute_percentile_ranks(ca_scores)

    # Build Cohort A results
    ca_results = ca_features[["canonical_work_id"]].copy()
    ca_results["cohort"] = "SANCTIONED"
    ca_results["anomaly_score"] = ca_scores
    ca_results["model_anomaly_label"] = ca_labels
    ca_results["percentile_rank"] = ca_percentiles
    ca_results["ml_signal_emitted"] = ca_percentiles <= signal_threshold_percentile
    ca_results["model_version"] = f"{model_version}_sanctioned"
    ca_results["ml_score_status"] = "SCORED"
    ca_results["ml_score_reason"] = None

    # Feature values for explainability
    for feat in COHORT_A_FEATURES:
        ca_results[f"feat_{feat}"] = ca_features[feat].values

    # Source fields for signal output
    ca_source_fields = str(
        ["sanction_amount", "sanction_delay_days", "cost_deviation_percentage"]
    )

    # Severity and explanation
    ca_results["severity"] = ca_results["percentile_rank"].apply(determine_severity)
    ca_results["explanation"] = None
    ca_results["source_fields"] = ca_source_fields

    emitted_mask_a = ca_results["ml_signal_emitted"] == True
    for idx in ca_results[emitted_mask_a].index:
        row = ca_results.loc[idx]
        feat_vals = {f: row[f"feat_{f}"] for f in COHORT_A_FEATURES}
        ca_results.loc[idx, "explanation"] = generate_explanation(
            "sanctioned", len(ca_features), row["percentile_rank"], feat_vals,
        )

    # -----------------------------------------------------------------------
    # Cohort B: Expenditure Works
    # -----------------------------------------------------------------------
    logger.info("Building Cohort B (Expenditure) feature matrix...")
    cb_features, cb_raw = build_cohort_b_features(df, reference_date)
    logger.info("Cohort B: %d eligible", len(cb_features))

    logger.info("Training Cohort B Isolation Forest...")
    cb_model, cb_scores, cb_labels = train_and_score(
        cb_features, COHORT_B_FEATURES, params,
    )
    cb_percentiles = compute_percentile_ranks(cb_scores)

    # Build Cohort B results
    cb_results = cb_features[["canonical_work_id"]].copy()
    cb_results["cohort"] = "EXPENDITURE"
    cb_results["anomaly_score"] = cb_scores
    cb_results["model_anomaly_label"] = cb_labels
    cb_results["percentile_rank"] = cb_percentiles
    cb_results["ml_signal_emitted"] = cb_percentiles <= signal_threshold_percentile
    cb_results["model_version"] = f"{model_version}_expenditure"
    cb_results["ml_score_status"] = "SCORED"
    cb_results["ml_score_reason"] = None

    for feat in COHORT_B_FEATURES:
        cb_results[f"feat_{feat}"] = cb_features[feat].values

    cb_source_fields = str(
        ["total_fund_disbursed", "payment_record_count",
         "vendor_work_count", "last_expenditure_date"]
    )

    cb_results["severity"] = cb_results["percentile_rank"].apply(determine_severity)
    cb_results["explanation"] = None
    cb_results["source_fields"] = cb_source_fields

    emitted_mask_b = cb_results["ml_signal_emitted"] == True
    for idx in cb_results[emitted_mask_b].index:
        row = cb_results.loc[idx]
        feat_vals = {f: row[f"feat_{f}"] for f in COHORT_B_FEATURES}
        cb_results.loc[idx, "explanation"] = generate_explanation(
            "expenditure", len(cb_features), row["percentile_rank"], feat_vals,
        )

    # -----------------------------------------------------------------------
    # Combine: NOT_SCORABLE works
    # -----------------------------------------------------------------------
    not_scorable_records = []
    for _, row in ca_not_scorable.iterrows():
        not_scorable_records.append({
            "work_id": row["canonical_work_id"],
            "cohort": "SANCTIONED",
            "anomaly_score": None,
            "model_anomaly_label": None,
            "percentile_rank": None,
            "ml_signal_emitted": False,
            "model_version": f"{model_version}_sanctioned",
            "ml_score_status": "NOT_SCORABLE",
            "ml_score_reason": row["ml_score_reason"],
            "severity": None,
            "explanation": None,
            "source_fields": ca_source_fields,
        })
        for feat in COHORT_A_FEATURES:
            not_scorable_records[-1][f"feat_{feat}"] = None

    # -----------------------------------------------------------------------
    # Merge scores into unified output
    # -----------------------------------------------------------------------
    # Rename canonical_work_id to work_id for output
    ca_out = ca_results.rename(columns={"canonical_work_id": "work_id"})
    cb_out = cb_results.rename(columns={"canonical_work_id": "work_id"})

    # Standardize columns for concatenation
    output_cols = [
        "work_id", "cohort", "anomaly_score", "model_anomaly_label",
        "percentile_rank", "ml_signal_emitted", "model_version",
        "ml_score_status", "ml_score_reason", "severity",
    ]
    feat_cols_a = [f"feat_{f}" for f in COHORT_A_FEATURES]
    feat_cols_b = [f"feat_{f}" for f in COHORT_B_FEATURES]

    # For the combined CSV we need a generic feature_values column
    def format_feature_values(row, feat_names):
        vals = {}
        for f in feat_names:
            v = row.get(f"feat_{f}")
            if v is not None and not (isinstance(v, float) and np.isnan(v)):
                vals[f] = float(v)
        return json.dumps(vals)

    ca_out["feature_values"] = ca_out.apply(
        lambda r: format_feature_values(r, COHORT_A_FEATURES), axis=1,
    )
    cb_out["feature_values"] = cb_out.apply(
        lambda r: format_feature_values(r, COHORT_B_FEATURES), axis=1,
    )

    final_cols = output_cols + ["feature_values", "explanation", "source_fields"]

    # Add not-scorable records
    ns_df = pd.DataFrame(not_scorable_records) if not_scorable_records else pd.DataFrame()
    if not ns_df.empty:
        ns_df["feature_values"] = "{}"
        ns_df = ns_df[
            [c for c in final_cols if c in ns_df.columns]
        ]

    all_scores = pd.concat(
        [ca_out[final_cols], cb_out[final_cols]]
        + ([ns_df] if not ns_df.empty else []),
        ignore_index=True,
    )

    # Ensure numeric columns retain proper dtype after concat with None rows
    for col in ["anomaly_score", "percentile_rank"]:
        all_scores[col] = pd.to_numeric(all_scores[col], errors="coerce")
    for col in ["model_anomaly_label"]:
        all_scores[col] = pd.to_numeric(all_scores[col], errors="coerce").astype("Int64")

    # -----------------------------------------------------------------------
    # Write output files
    # -----------------------------------------------------------------------
    scores_path = os.path.join(output_dir, "ml_anomaly_scores.csv")
    all_scores.to_csv(scores_path, index=False)
    logger.info("Wrote ml_anomaly_scores.csv: %d rows", len(all_scores))

    # Build monitoring signals (only for emitted works)
    ca_signals_input = ca_out[ca_out["ml_signal_emitted"] == True].copy()
    cb_signals_input = cb_out[cb_out["ml_signal_emitted"] == True].copy()
    signals_input = pd.concat([ca_signals_input, cb_signals_input], ignore_index=True)

    ml_signals = build_monitoring_signals(signals_input, signal_threshold_percentile)
    signals_path = os.path.join(output_dir, "ml_anomaly_signals.csv")
    ml_signals.to_csv(signals_path, index=False)
    logger.info("Wrote ml_anomaly_signals.csv: %d signals", len(ml_signals))

    # -----------------------------------------------------------------------
    # Save models
    # -----------------------------------------------------------------------
    ca_model_path = os.path.join(artifacts_dir, "isolation_forest_sanctioned.joblib")
    cb_model_path = os.path.join(artifacts_dir, "isolation_forest_expenditure.joblib")
    joblib.dump(ca_model, ca_model_path)
    joblib.dump(cb_model, cb_model_path)
    logger.info("Saved Cohort A model: %s", ca_model_path)
    logger.info("Saved Cohort B model: %s", cb_model_path)

    # Verify models load and produce identical scores
    ca_model_check = joblib.load(ca_model_path)
    ca_scores_check = ca_model_check.decision_function(
        ca_features[COHORT_A_FEATURES].values
    )
    assert np.allclose(ca_scores, ca_scores_check), (
        "Cohort A model reload produced different scores!"
    )

    cb_model_check = joblib.load(cb_model_path)
    cb_scores_check = cb_model_check.decision_function(
        cb_features[COHORT_B_FEATURES].values
    )
    assert np.allclose(cb_scores, cb_scores_check), (
        "Cohort B model reload produced different scores!"
    )
    logger.info("Model reload verification: PASSED")

    # -----------------------------------------------------------------------
    # Save metadata
    # -----------------------------------------------------------------------
    training_meta = build_training_metadata(
        len(ca_features), len(cb_features),
        reference_date_str, signal_threshold_percentile, params, model_version,
    )
    meta_path = os.path.join(artifacts_dir, "training_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(training_meta, f, indent=2, ensure_ascii=False)

    ft_json = build_feature_transforms_json()
    ft_path = os.path.join(artifacts_dir, "feature_transforms.json")
    with open(ft_path, "w", encoding="utf-8") as f:
        json.dump(ft_json, f, indent=2, ensure_ascii=False)

    # -----------------------------------------------------------------------
    # Build training profile
    # -----------------------------------------------------------------------
    overlap_ids = set(ca_out["work_id"]) & set(cb_out["work_id"])

    profile = {
        "reference_date": reference_date_str,
        "signal_threshold_percentile": signal_threshold_percentile,
        "total_works_in_master": len(df),
        "cohort_a_sanctioned": {
            "total_sanctioned": int(df["source_sanctioned"].sum()),
            "eligible_scored": len(ca_features),
            "not_scorable": len(ca_not_scorable),
            "model_anomaly_label_minus1": int((ca_labels == -1).sum()),
            "model_anomaly_label_plus1": int((ca_labels == 1).sum()),
            "ml_signals_emitted": int(ca_results["ml_signal_emitted"].sum()),
            "score_min": float(ca_scores.min()),
            "score_max": float(ca_scores.max()),
            "score_median": float(np.median(ca_scores)),
            "score_mean": float(ca_scores.mean()),
            "score_std": float(ca_scores.std()),
            "severity_counts": (
                ca_results[ca_results["ml_signal_emitted"]]
                ["severity"].value_counts().to_dict()
            ),
        },
        "cohort_b_expenditure": {
            "total_expenditure": int(df["source_expenditure"].sum()),
            "eligible_scored": len(cb_features),
            "not_scorable": 0,
            "model_anomaly_label_minus1": int((cb_labels == -1).sum()),
            "model_anomaly_label_plus1": int((cb_labels == 1).sum()),
            "ml_signals_emitted": int(cb_results["ml_signal_emitted"].sum()),
            "score_min": float(cb_scores.min()),
            "score_max": float(cb_scores.max()),
            "score_median": float(np.median(cb_scores)),
            "score_mean": float(cb_scores.mean()),
            "score_std": float(cb_scores.std()),
            "severity_counts": (
                cb_results[cb_results["ml_signal_emitted"]]
                ["severity"].value_counts().to_dict()
            ),
        },
        "overlap_a_b_count": len(overlap_ids),
        "total_ml_signals_emitted": (
            int(ca_results["ml_signal_emitted"].sum())
            + int(cb_results["ml_signal_emitted"].sum())
        ),
        "total_scores_rows": len(all_scores),
    }

    profile_path = os.path.join(output_dir, "ml_training_profile.json")
    with open(profile_path, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2, ensure_ascii=False)
    logger.info("Wrote ml_training_profile.json")

    return {
        "profile": profile,
        "ca_model": ca_model,
        "cb_model": cb_model,
        "ca_features": ca_features,
        "cb_features": cb_features,
        "ca_scores": ca_scores,
        "cb_scores": cb_scores,
        "ca_labels": ca_labels,
        "cb_labels": cb_labels,
        "ca_percentiles": ca_percentiles,
        "cb_percentiles": cb_percentiles,
        "all_scores_df": all_scores,
        "ml_signals_df": ml_signals,
    }
