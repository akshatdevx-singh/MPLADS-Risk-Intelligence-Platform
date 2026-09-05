"""Pipeline runner to generate Stage 5B Risk Profiles for all canonical works.

Outputs:
1. data/features/risk_profiles.csv
2. data/features/risk_profiles_detail.json
3. data/features/risk_profile_summary.json

Authoritative Specification: data/methodology/STAGE_5A_EVIDENCE_FUSION_METHODOLOGY_v1.2.md
"""

import os
import sys
import time
import json
import argparse
from collections import defaultdict
from typing import Optional
import pandas as pd
import numpy as np

from backend.services.evidence_fusion import (
    fuse_work_risk,
    DIMENSION_WEIGHTS,
)


def run_fusion_pipeline(
    base_dir: Optional[str] = None,
    limit: Optional[int] = None,
    save_detail_json: bool = True,
) -> None:
    """Executes full risk fusion across works_master.csv and exports outputs."""
    if base_dir is None:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    t_start = time.time()
    print("=" * 70)
    print("STAGE 5B: EVIDENCE FUSION & RISK PROFILE GENERATION")
    print("=" * 70)

    # 1. File paths
    wm_path = os.path.join(base_dir, "data", "features", "works_master.csv")
    ms_path = os.path.join(base_dir, "data", "features", "monitoring_signals.csv")
    ml_sig_path = os.path.join(base_dir, "data", "features", "ml_anomaly_signals.csv")
    ml_sco_path = os.path.join(base_dir, "data", "features", "ml_anomaly_scores.csv")

    out_csv = os.path.join(base_dir, "data", "features", "risk_profiles.csv")
    out_detail = os.path.join(base_dir, "data", "features", "risk_profiles_detail.json")
    out_summary = os.path.join(base_dir, "data", "features", "risk_profile_summary.json")

    print(f"Loading datasets from {os.path.join(base_dir, 'data', 'features')}...")
    wm = pd.read_csv(wm_path)
    ms = pd.read_csv(ms_path)
    ml_sig = pd.read_csv(ml_sig_path)
    ml_sco = pd.read_csv(ml_sco_path)

    total_master_works = len(wm)
    print(f"Loaded {total_master_works:,} master works.")
    print(f"Loaded {len(ms):,} deterministic signals.")
    print(f"Loaded {len(ml_sig):,} ML anomaly signals.")

    # 2. Index signals by work_id for fast lookup
    print("Indexing signals by work_id...")
    t_idx = time.time()
    ms_by_work = defaultdict(list)
    for r in ms.to_dict(orient="records"):
        ms_by_work[r["work_id"]].append(r)

    ml_by_work = defaultdict(list)
    for r in ml_sig.to_dict(orient="records"):
        ml_by_work[r["work_id"]].append(r)

    ml_sco_by_work = {}
    for r in ml_sco.to_dict(orient="records"):
        ml_sco_by_work[r["work_id"]] = r

    print(f"Signals indexed in {time.time() - t_idx:.2f}s.")

    # 3. Process works
    target_rows = wm if limit is None else wm.head(limit)
    num_to_process = len(target_rows)
    print(f"Fusing risk profiles for {num_to_process:,} canonical works...")

    profiles_records = []
    details_dict = {}

    t_proc = time.time()
    for idx, row in enumerate(target_rows.itertuples(), start=1):
        wid = row.canonical_work_id
        s_sanc = bool(row.source_sanctioned)
        s_exp = bool(row.source_expenditure)
        s_comp = bool(row.source_completed)
        has_img = bool(row.evidence_image_available) if pd.notna(row.evidence_image_available) else False

        w_ms = ms_by_work.get(wid, [])
        w_ml = ml_by_work.get(wid, [])
        w_ml_sco = ml_sco_by_work.get(wid)

        profile, detail = fuse_work_risk(
            work_id=wid,
            source_sanctioned=s_sanc,
            source_expenditure=s_exp,
            source_completed=s_comp,
            evidence_image_available=has_img,
            monitoring_signals=w_ms,
            ml_signals=w_ml,
            ml_score_record=w_ml_sco,
        )

        profiles_records.append(profile.model_dump())
        if save_detail_json:
            details_dict[wid] = detail.model_dump()

        if idx % 5000 == 0 or idx == num_to_process:
            elapsed = time.time() - t_proc
            rate = idx / elapsed if elapsed > 0 else 0
            print(f"  Processed {idx:,}/{num_to_process:,} works ({rate:.0f} works/s)")

    # 4. Convert to DataFrame and Export CSV
    df_profiles = pd.DataFrame(profiles_records)

    # Column ordering strictly matching §22.2
    export_columns = [
        "work_id",
        "overall_priority",
        "priority_band",
        "evidence_strength",
        "data_coverage_pct",
        "financial_score",
        "compliance_score",
        "operational_score",
        "relationship_score",
        "evidence_score",
        "recommended_action",
        "active_family_count",
        "effective_independent_count",
        "total_signal_count",
        "ml_observation_present",
    ]

    df_profiles = df_profiles[export_columns]
    print(f"Saving risk profiles to {out_csv}...")
    df_profiles.to_csv(out_csv, index=False)
    print(f"Saved {len(df_profiles):,} rows to {out_csv}.")

    # 5. Export Details JSON if requested
    if save_detail_json:
        print(f"Saving detailed explanations to {out_detail}...")
        with open(out_detail, "w", encoding="utf-8") as f:
            json.dump(details_dict, f, indent=2)
        print(f"Saved {len(details_dict):,} structured details to {out_detail}.")

    # 6. Compute Aggregate Summary Statistics
    print("Computing aggregate summary statistics...")
    band_counts = df_profiles["priority_band"].value_counts().to_dict()
    strength_counts = df_profiles["evidence_strength"].value_counts().to_dict()
    action_counts = df_profiles["recommended_action"].value_counts().to_dict()
    coverage_counts = df_profiles["data_coverage_pct"].value_counts().to_dict()

    dim_stats = {}
    for col in ["financial_score", "compliance_score", "operational_score", "relationship_score", "evidence_score"]:
        series = df_profiles[col].dropna()
        dim_stats[col] = {
            "assessed_count": int(len(series)),
            "unassessed_count": int(df_profiles[col].isna().sum()),
            "mean": round(float(series.mean()), 2) if len(series) > 0 else None,
            "median": round(float(series.median()), 2) if len(series) > 0 else None,
            "min": round(float(series.min()), 2) if len(series) > 0 else None,
            "max": round(float(series.max()), 2) if len(series) > 0 else None,
        }

    summary = {
        "pipeline_version": "Stage 5B v1.0",
        "methodology_reference": "data/methodology/STAGE_5A_EVIDENCE_FUSION_METHODOLOGY_v1.2.md",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_canonical_works": len(df_profiles),
        "unique_work_ids": int(df_profiles["work_id"].nunique()),
        "priority_distribution": {
            "mean": round(float(df_profiles["overall_priority"].mean()), 2),
            "median": round(float(df_profiles["overall_priority"].median()), 2),
            "min": round(float(df_profiles["overall_priority"].min()), 2),
            "max": round(float(df_profiles["overall_priority"].max()), 2),
        },
        "priority_bands": {str(k): int(v) for k, v in band_counts.items()},
        "priority_bands_pct": {
            str(k): round(int(v) / len(df_profiles) * 100.0, 2) for k, v in band_counts.items()
        },
        "evidence_strength": {str(k): int(v) for k, v in strength_counts.items()},
        "evidence_strength_pct": {
            str(k): round(int(v) / len(df_profiles) * 100.0, 2) for k, v in strength_counts.items()
        },
        "data_coverage": {f"{k}%": int(v) for k, v in coverage_counts.items()},
        "data_coverage_pct": {
            f"{k}%": round(int(v) / len(df_profiles) * 100.0, 2) for k, v in coverage_counts.items()
        },
        "recommended_actions": {str(k): int(v) for k, v in action_counts.items()},
        "recommended_actions_pct": {
            str(k): round(int(v) / len(df_profiles) * 100.0, 2) for k, v in action_counts.items()
        },
        "dimension_statistics": dim_stats,
        "ml_observation_present_count": int(df_profiles["ml_observation_present"].sum()),
    }

    print(f"Saving summary report to {out_summary}...")
    with open(out_summary, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    total_time = time.time() - t_start
    print("=" * 70)
    print(f"STAGE 5B PIPELINE COMPLETE IN {total_time:.2f}s")
    print(f"Processed: {len(df_profiles):,} works | Unique IDs: {summary['unique_work_ids']:,}")
    print("Priority Bands:", summary["priority_bands"])
    print("Evidence Strength:", summary["evidence_strength"])
    print("Recommended Actions:", summary["recommended_actions"])
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Stage 5B Risk Fusion Pipeline")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of works for testing")
    parser.add_argument("--no-detail-json", action="store_true", help="Skip detail JSON for faster run")
    args = parser.parse_args()

    run_fusion_pipeline(limit=args.limit, save_detail_json=not args.no_detail_json)
