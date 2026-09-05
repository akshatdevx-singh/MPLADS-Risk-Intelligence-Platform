"""Script to execute MonitoringEngine on works_master.csv and output signals and profile."""

import os
import sys
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.services.monitoring_engine import MonitoringEngine

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def run():
    features_dir = os.path.join(BASE_DIR, "data", "features")
    master_csv = os.path.join(features_dir, "works_master.csv")
    out_csv = os.path.join(features_dir, "monitoring_signals.csv")
    out_json = os.path.join(features_dir, "monitoring_profile.json")

    print("================================================================================")
    print("STAGE 3: DETERMINISTIC MONITORING & ANOMALY SIGNAL ENGINE EXECUTION")
    print("================================================================================")

    engine = MonitoringEngine()
    df_signals, profile = engine.run_pipeline(master_csv, out_csv, out_json)

    print(f"Signals file generated: {out_csv} ({os.path.getsize(out_csv):,} bytes)")
    print(f"Total Works Evaluated:                    {profile['total_works_evaluated']:,}")
    print(f"Works with at least one signal:           {profile['works_with_at_least_one_signal']:,} ({profile['works_with_at_least_one_signal']/profile['total_works_evaluated']*100:.1f}%)")
    print(f"Works with zero signals:                  {profile['works_with_zero_signals']:,} ({profile['works_with_zero_signals']/profile['total_works_evaluated']*100:.1f}%)")
    print(f"Total signals generated:                  {profile['total_signals_generated']:,}")
    print(f"Works with multiple independent categories: {profile['works_with_multiple_independent_categories']:,}")

    print("\n--- SIGNALS BY CATEGORY ---")
    for cat, cnt in profile['signals_by_category'].items():
        print(f"  {cat:20}: {cnt:,}")

    print("\n--- SIGNALS BY SEVERITY ---")
    for sev, cnt in profile['signals_by_severity'].items():
        print(f"  {sev:20}: {cnt:,}")

    print("\n--- SIGNALS BY TYPE ---")
    for stype, cnt in profile['signals_by_type'].items():
        print(f"  {stype:35}: {cnt:,}")

    print(f"\nSaved profile JSON to: {out_json}")
    print("================================================================================")
    return df_signals, profile


if __name__ == "__main__":
    run()
