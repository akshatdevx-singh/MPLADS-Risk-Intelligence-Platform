"""Re-run Section 6 Sanity Check across 10 diverse required sample types."""

import os
import sys
import pandas as pd

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
df_sig = pd.read_csv(os.path.join(BASE_DIR, "data", "features", "monitoring_signals.csv"))
df_mas = pd.read_csv(os.path.join(BASE_DIR, "data", "features", "works_master.csv"))

def get_work(wid):
    m = df_mas[df_mas['canonical_work_id'] == wid].iloc[0].to_dict()
    s = df_sig[df_sig['work_id'] == wid].to_dict(orient='records')
    return m, s

# 1. Sanctioned-only work (source_sanctioned=True, exp=False, comp=False)
w1 = df_mas[(df_mas['source_sanctioned'] == True) & (df_mas['source_expenditure'] == False) & (df_mas['source_completed'] == False)]['canonical_work_id'].iloc[0]

# 2. Sanctioned + Expenditure (source_sanctioned=True, exp=True, comp=False)
w2 = df_mas[(df_mas['source_sanctioned'] == True) & (df_mas['source_expenditure'] == True) & (df_mas['source_completed'] == False)]['canonical_work_id'].iloc[0]

# 3. Completed work (source_completed=True, status='Work Completed')
w3 = df_mas[(df_mas['source_completed'] == True) & (df_mas['work_status'] == 'Work Completed')]['canonical_work_id'].iloc[0]

# 4. Status sync case (source_completed=True, status!='Work Completed')
w4 = df_mas[(df_mas['source_completed'] == True) & (df_mas['work_status'] != 'Work Completed')]['canonical_work_id'].iloc[0]

# 5. Peer cost case (PEER_COST_DEVIATION)
w5 = df_sig[df_sig['signal_type'] == 'PEER_COST_DEVIATION']['work_id'].iloc[0]

# 6. Financial case (HIGH_UTILISATION)
w6 = df_sig[df_sig['signal_type'] == 'HIGH_UTILISATION']['work_id'].iloc[0]

# 7. Repeated vendor case (REPEATED_VENDOR_ENGAGEMENT)
w7 = df_sig[df_sig['signal_type'] == 'REPEATED_VENDOR_ENGAGEMENT']['work_id'].iloc[0]

# 8. Missing evidence case (EVIDENCE_IMAGE_UNAVAILABLE)
w8 = df_sig[df_sig['signal_type'] == 'EVIDENCE_IMAGE_UNAVAILABLE']['work_id'].iloc[0]

# 9. Normal / no-signal work (zero signals)
wids_with_sigs = set(df_sig['work_id'])
normal_wids = [wid for wid in df_mas['canonical_work_id'] if wid not in wids_with_sigs]
w9 = normal_wids[0] if normal_wids else 'NONE'

# 10. Data quality case (MISSING_DESCRIPTION)
w10 = df_sig[df_sig['signal_type'] == 'MISSING_DESCRIPTION']['work_id'].iloc[0]

samples = [
    ('1. Sanctioned-only work', w1),
    ('2. Sanctioned + Expenditure work', w2),
    ('3. Completed work (Normal completed status)', w3),
    ('4. Status Synchronization observation', w4),
    ('5. Peer cost deviation case', w5),
    ('6. Financial case (High Utilisation)', w6),
    ('7. Repeated vendor engagement case', w7),
    ('8. Evidence image unavailable case', w8),
    ('9. Normal work (0 signals)', w9),
    ('10. Data quality case (Missing description)', w10),
]

for label, wid in samples:
    print('=' * 80)
    print(f'SAMPLE: {label}')
    print(f'Work ID: {wid}')
    if wid == 'NONE':
        print('No work found')
        continue
    m, s = get_work(wid)
    print(f"Source Flags: Sanct={m.get('source_sanctioned')}, Exp={m.get('source_expenditure')}, Comp={m.get('source_completed')}")
    print(f"Actual Features: State={m.get('state')}, Category={m.get('work_category')}, Status={m.get('work_status')}")
    print(f"Financials: SancAmt={m.get('sanction_amount')}, Disbursed={m.get('total_fund_disbursed')}, UtilPct={m.get('utilisation_percentage')}, CompAmt={m.get('completed_amount')}")
    print(f"Timeline: RecDate={m.get('recommended_date')}, SancDate={m.get('sanction_date')}, DelayDays={m.get('sanction_delay_days')}, StaleDays={m.get('stale_sanction_inactivity_days')}")
    print(f"Vendor & Peer: Vendor={m.get('primary_vendor_name')}, VendorCount={m.get('vendor_work_count')}, PeerMed={m.get('peer_median')}, PeerCostDev={m.get('cost_deviation_percentage')}")
    print(f"Evidence Image Available: {m.get('evidence_image_available')}")
    print(f"Signals Generated ({len(s)}):")
    if len(s) == 0:
        print("  [NONE] Zero monitoring signals generated for this work.")
    for sig in s:
        print(f"  [{sig['severity']:9}] {sig['signal_type']:30} | {sig['explanation']}")
        print(f"               Observed: {sig['observed_value']} | Threshold: {sig['threshold']} | Provenance: {sig['provenance']}")
