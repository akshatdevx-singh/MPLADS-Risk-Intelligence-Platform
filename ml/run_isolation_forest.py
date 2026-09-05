"""
Runner script for the Isolation Forest anomaly detection pipeline.

Stage 4B — Executable entry point.

Usage:
    python ml/run_isolation_forest.py [--reference-date YYYY-MM-DD]
                                      [--threshold PERCENTILE]

This script is idempotent: running twice with identical inputs produces
equivalent outputs without appending duplicate data.
"""

import os
import sys
import argparse
import json
import logging

# Ensure project root is on path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from ml.isolation_forest import (
    run_pipeline,
    DEFAULT_REFERENCE_DATE,
    DEFAULT_SIGNAL_THRESHOLD_PERCENTILE,
    IF_PARAMS,
    COHORT_A_FEATURES,
    COHORT_B_FEATURES,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Run Isolation Forest anomaly detection on MPLADS works_master.csv"
    )
    parser.add_argument(
        "--reference-date",
        default=DEFAULT_REFERENCE_DATE,
        help=f"Reference date for age calculations (default: {DEFAULT_REFERENCE_DATE})",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=DEFAULT_SIGNAL_THRESHOLD_PERCENTILE,
        help=(
            "Signal emission threshold percentile "
            f"(default: {DEFAULT_SIGNAL_THRESHOLD_PERCENTILE})"
        ),
    )
    args = parser.parse_args()

    works_master_path = os.path.join(BASE_DIR, "data", "features", "works_master.csv")
    output_dir = os.path.join(BASE_DIR, "data", "features")
    artifacts_dir = os.path.join(BASE_DIR, "ml", "artifacts")

    print("=" * 80)
    print("STAGE 4B: ISOLATION FOREST ANOMALY DETECTION")
    print("=" * 80)
    print(f"Reference Date:           {args.reference_date}")
    print(f"Signal Threshold:         {args.threshold}th percentile")
    print(f"Input:                    {works_master_path}")
    print(f"Output directory:         {output_dir}")
    print(f"Artifacts directory:      {artifacts_dir}")
    print(f"Cohort A features:        {COHORT_A_FEATURES}")
    print(f"Cohort B features:        {COHORT_B_FEATURES}")
    print(f"IF parameters:            {IF_PARAMS}")
    print("=" * 80)
    print()

    result = run_pipeline(
        works_master_path=works_master_path,
        output_dir=output_dir,
        artifacts_dir=artifacts_dir,
        reference_date_str=args.reference_date,
        signal_threshold_percentile=args.threshold,
    )

    profile = result["profile"]

    # -----------------------------------------------------------------------
    # Report results
    # -----------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("RESULTS")
    print("=" * 80)

    print(f"\nTotal works in master:  {profile['total_works_in_master']}")

    # Cohort A
    ca = profile["cohort_a_sanctioned"]
    print(f"\n--- COHORT A (SANCTIONED) ---")
    print(f"  Eligible scored:      {ca['eligible_scored']}")
    print(f"  Not scorable:         {ca['not_scorable']}")
    print(f"  model_anomaly_label = -1: {ca['model_anomaly_label_minus1']}")
    print(f"  model_anomaly_label = +1: {ca['model_anomaly_label_plus1']}")
    print(f"  ML signals emitted:   {ca['ml_signals_emitted']}")
    print(f"  Score min:            {ca['score_min']:.6f}")
    print(f"  Score max:            {ca['score_max']:.6f}")
    print(f"  Score median:         {ca['score_median']:.6f}")
    print(f"  Score mean:           {ca['score_mean']:.6f}")
    print(f"  Score std:            {ca['score_std']:.6f}")
    print(f"  Severity counts:      {ca['severity_counts']}")

    # Cohort B
    cb = profile["cohort_b_expenditure"]
    print(f"\n--- COHORT B (EXPENDITURE) ---")
    print(f"  Eligible scored:      {cb['eligible_scored']}")
    print(f"  Not scorable:         {cb['not_scorable']}")
    print(f"  model_anomaly_label = -1: {cb['model_anomaly_label_minus1']}")
    print(f"  model_anomaly_label = +1: {cb['model_anomaly_label_plus1']}")
    print(f"  ML signals emitted:   {cb['ml_signals_emitted']}")
    print(f"  Score min:            {cb['score_min']:.6f}")
    print(f"  Score max:            {cb['score_max']:.6f}")
    print(f"  Score median:         {cb['score_median']:.6f}")
    print(f"  Score mean:           {cb['score_mean']:.6f}")
    print(f"  Score std:            {cb['score_std']:.6f}")
    print(f"  Severity counts:      {cb['severity_counts']}")

    # Overlap
    print(f"\n--- OVERLAP ---")
    print(f"  A∩B overlap works:    {profile['overlap_a_b_count']}")
    print(f"  Total ML signals:     {profile['total_ml_signals_emitted']}")
    print(f"  Total score rows:     {profile['total_scores_rows']}")

    # -----------------------------------------------------------------------
    # Top anomalies
    # -----------------------------------------------------------------------
    scores_df = result["all_scores_df"]
    print("\n" + "=" * 80)
    print("TOP 10 ANOMALOUS WORKS — COHORT A (SANCTIONED)")
    print("=" * 80)
    ca_scored = scores_df[
        (scores_df["cohort"] == "SANCTIONED")
        & (scores_df["ml_score_status"] == "SCORED")
    ].nsmallest(10, "anomaly_score")
    for i, (_, row) in enumerate(ca_scored.iterrows(), 1):
        print(f"\n  #{i}: {row['work_id']}")
        print(f"      anomaly_score:       {row['anomaly_score']:.6f}")
        print(f"      percentile_rank:     {row['percentile_rank']:.2f}")
        print(f"      model_anomaly_label: {row['model_anomaly_label']}")
        print(f"      ml_signal_emitted:   {row['ml_signal_emitted']}")
        print(f"      severity:            {row['severity']}")
        print(f"      feature_values:      {row['feature_values']}")
        print(f"      model_version:       {row['model_version']}")

    print("\n" + "=" * 80)
    print("TOP 10 ANOMALOUS WORKS — COHORT B (EXPENDITURE)")
    print("=" * 80)
    cb_scored = scores_df[
        (scores_df["cohort"] == "EXPENDITURE")
        & (scores_df["ml_score_status"] == "SCORED")
    ].nsmallest(10, "anomaly_score")
    for i, (_, row) in enumerate(cb_scored.iterrows(), 1):
        print(f"\n  #{i}: {row['work_id']}")
        print(f"      anomaly_score:       {row['anomaly_score']:.6f}")
        print(f"      percentile_rank:     {row['percentile_rank']:.2f}")
        print(f"      model_anomaly_label: {row['model_anomaly_label']}")
        print(f"      ml_signal_emitted:   {row['ml_signal_emitted']}")
        print(f"      severity:            {row['severity']}")
        print(f"      feature_values:      {row['feature_values']}")
        print(f"      model_version:       {row['model_version']}")

    # Bottom 5 (least anomalous) per cohort
    print("\n" + "=" * 80)
    print("LEAST ANOMALOUS WORKS — COHORT A (top 5)")
    print("=" * 80)
    ca_least = scores_df[
        (scores_df["cohort"] == "SANCTIONED")
        & (scores_df["ml_score_status"] == "SCORED")
    ].nlargest(5, "anomaly_score")
    for i, (_, row) in enumerate(ca_least.iterrows(), 1):
        print(f"  #{i}: {row['work_id']}  score={row['anomaly_score']:.6f}  "
              f"pctile={row['percentile_rank']:.2f}")

    print("\n" + "=" * 80)
    print("LEAST ANOMALOUS WORKS — COHORT B (top 5)")
    print("=" * 80)
    cb_least = scores_df[
        (scores_df["cohort"] == "EXPENDITURE")
        & (scores_df["ml_score_status"] == "SCORED")
    ].nlargest(5, "anomaly_score")
    for i, (_, row) in enumerate(cb_least.iterrows(), 1):
        print(f"  #{i}: {row['work_id']}  score={row['anomaly_score']:.6f}  "
              f"pctile={row['percentile_rank']:.2f}")

    print("\n" + "=" * 80)
    print("STAGE 4B EXECUTION COMPLETE")
    print("=" * 80)

    return result


if __name__ == "__main__":
    main()
