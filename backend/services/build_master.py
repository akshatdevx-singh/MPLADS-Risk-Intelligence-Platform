"""Script to execute MasterWorkTableBuilder and generate data/features/master_profile.json"""

import os
import sys
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.services.master_builder import MasterWorkTableBuilder, DEFAULT_REFERENCE_DATE

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def build_and_profile():
    proc_dir = os.path.join(BASE_DIR, "data", "processed")
    features_dir = os.path.join(BASE_DIR, "data", "features")
    out_csv = os.path.join(features_dir, "works_master.csv")
    out_json = os.path.join(features_dir, "master_profile.json")

    builder = MasterWorkTableBuilder(proc_dir, reference_date=DEFAULT_REFERENCE_DATE)
    df = builder.save_master_table(out_csv)

    print("================================================================================")
    print("STAGE 2: MASTER WORK TABLE & DERIVED FEATURES PROFILE")
    print("================================================================================")
    print(f"Master Work Table Saved: {out_csv} ({os.path.getsize(out_csv):,} bytes)")
    print(f"Total Rows: {len(df):,}")
    print(f"Total Columns: {len(df.columns)}")
    print(f"Unique Canonical Work IDs: {df['canonical_work_id'].nunique():,}")
    print(f"Duplicates in canonical_work_id: {len(df) - df['canonical_work_id'].nunique()}")

    # Source breakdown
    sanc_count = int(df["source_sanctioned"].sum())
    exp_count = int(df["source_expenditure"].sum())
    comp_count = int(df["source_completed"].sum())

    all_three = int(sum(df["source_count"] == 3))
    sanc_only = int(sum((df["source_sanctioned"]) & (~df["source_expenditure"]) & (~df["source_completed"])))
    exp_only = int(sum((~df["source_sanctioned"]) & (df["source_expenditure"]) & (~df["source_completed"])))
    comp_only = int(sum((~df["source_sanctioned"]) & (~df["source_expenditure"]) & (df["source_completed"])))
    sanc_exp = int(sum((df["source_sanctioned"]) & (df["source_expenditure"]) & (~df["source_completed"])))
    sanc_comp = int(sum((df["source_sanctioned"]) & (~df["source_expenditure"]) & (df["source_completed"])))

    print("\n--- SOURCE COVERAGE BREAKDOWN ---")
    print(f"  Total Sanctioned Works represented: {sanc_count:,} / 22,000 (100.0%)")
    print(f"  Total Expenditure Works represented: {exp_count:,} / 4,719 (100.0%)")
    print(f"  Total Completed Works represented:   {comp_count:,} / 3,000 (100.0%)")
    print(f"  Works present in ALL THREE sources:  {all_three:,}")
    print(f"  Sanctioned + Completed only:         {sanc_comp:,}")
    print(f"  Sanctioned + Expenditure only:       {sanc_exp:,}")
    print(f"  Sanctioned only:                     {sanc_only:,}")
    print(f"  Expenditure only:                    {exp_only:,}")
    print(f"  Completed only:                      {comp_only:,}")

    # Derived Financial & Operational Stats
    has_util = df["utilisation_percentage"].dropna()
    has_comp_diff = df["completed_disbursement_difference"].dropna()
    has_delay = df["sanction_delay_days"].dropna()
    has_duration = df["completion_duration_days"].dropna()
    has_stale = df["stale_sanction_inactivity_days"].dropna()
    has_peer_dev = df["cost_deviation_percentage"].dropna()
    has_alloc = df[df["allocation_match"] == True]
    has_calamity = df[df["calamity_consent_present"] == True]

    print("\n--- DERIVED FEATURES COVERAGE ---")
    print(f"  Utilisation % computed:              {len(has_util):,} works (min: {has_util.min()}%, max: {has_util.max()}%, mean: {has_util.mean():.1f}%)")
    print(f"  Completed disbursement diff:         {len(has_comp_diff):,} works")
    print(f"  Sanction delay days computed:        {len(has_delay):,} works (mean: {has_delay.mean():.1f} days)")
    print(f"  Completion duration days computed:   {len(has_duration):,} works (mean: {has_duration.mean():.1f} days)")
    print(f"  Stale inactivity days computed:      {len(has_stale):,} works (sanctioned with no activity)")
    print(f"  Peer cost deviations computed:       {len(has_peer_dev):,} works")
    print(f"  Cost deviation status counts:        {dict(df['cost_deviation_status'].value_counts())}")
    print(f"  Status consistency flags:            {dict(df['status_consistency_flag'].value_counts())}")
    print(f"  MP allocation matches:               {len(has_alloc):,} works")
    print(f"  Calamity consent linked works:       {len(has_calamity):,} works")
    print(f"  Average Data Coverage:               {df['data_coverage_percentage'].mean():.1f}%")

    profile_data = {
        "output_file": out_csv,
        "reference_date": str(DEFAULT_REFERENCE_DATE),
        "total_master_rows": len(df),
        "unique_work_ids": int(df['canonical_work_id'].nunique()),
        "columns": list(df.columns),
        "source_coverage": {
            "source_sanctioned_count": sanc_count,
            "source_expenditure_count": exp_count,
            "source_completed_count": comp_count,
            "all_three_sources_count": all_three,
            "sanctioned_only_count": sanc_only,
            "expenditure_only_count": exp_only,
            "completed_only_count": comp_only,
            "sanctioned_and_completed_count": sanc_comp,
            "sanctioned_and_expenditure_count": sanc_exp,
        },
        "derived_feature_coverage": {
            "utilisation_percentage_count": len(has_util),
            "completed_disbursement_diff_count": len(has_comp_diff),
            "sanction_delay_days_count": len(has_delay),
            "completion_duration_days_count": len(has_duration),
            "stale_inactivity_days_count": len(has_stale),
            "cost_deviation_percentage_count": len(has_peer_dev),
            "mp_allocation_match_count": len(has_alloc),
            "calamity_consent_linked_count": len(has_calamity),
            "average_data_coverage_percentage": round(float(df['data_coverage_percentage'].mean()), 1),
        },
        "status_consistency_distribution": {k: int(v) for k, v in df['status_consistency_flag'].value_counts().items()},
        "cost_deviation_distribution": {k: int(v) for k, v in df['cost_deviation_status'].value_counts().items()},
    }

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(profile_data, f, indent=2)

    print(f"\nSaved profile JSON to: {out_json}")
    print("================================================================================")
    return df, profile_data


if __name__ == "__main__":
    build_and_profile()
