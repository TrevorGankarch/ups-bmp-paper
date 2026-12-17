#!/usr/bin/env python3
"""
bmp_alignment.py — UPS-BMP ontology rule engine vs explainable ML alerts.

Implements the six practices declared in ontology/ups_bmp.ttl over the hourly
BMS observation table, runs the chronologically-validated LogReg risk model
(same protocol as the shipped Kaggle notebook), and reports day-level
alignment: concordant / practice-only / model-only.

Usage: python3 scripts/bmp_alignment.py [path/to/bms_on_battery_hourly_ml_v2.csv]
"""
import sys, json, os
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import average_precision_score

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, "..", "..", "bms-on-battery-dataset", "bms_on_battery_hourly_ml_v2.csv")

# ---- parameters (defaults mirror the TTL) ----
P = dict(max_transfers_per_day=4, unattended_start=0, unattended_end=5,
         max_consecutive_ob=4, pq_burst_per_hour=5, exercise_interval_days=30)

df = pd.read_csv(CSV, parse_dates=["timestamp_utc"])
df = df.sort_values("timestamp_utc").reset_index(drop=True)
df["hour_local"] = pd.to_datetime(df["timestamp_local_plus10"], utc=True).dt.hour
df["date"] = pd.to_datetime(df["timestamp_local_plus10"], utc=True).dt.date

df["on_ob"] = (df.on_battery_alarm_rows + df.on_battery_normal_rows) > 0

# ---------- BMP rule engine (mirrors ups_bmp.ttl) ----------
def bmp01():  # excessive transfer frequency (per day)
    per_day = df.on_ob.astype(int).groupby(df.date).transform("sum")
    return per_day > P["max_transfers_per_day"]

def bmp02():
    return df.on_ob & df.hour_local.between(P["unattended_start"], P["unattended_end"])

def bmp03():
    s = df.on_ob.astype(int)
    run = s.groupby((s != s.shift()).cumsum()).cumcount() + 1
    return (run >= P["max_consecutive_ob"]) & df.on_ob

def bmp04():
    return df.non_ob_event_rows >= P["pq_burst_per_hour"]

def bmp05():
    return df.on_battery_alarm_rows >= 1

def bmp06():
    days = df.assign(ob=df.on_ob).groupby("date").ob.any()
    bad, run = pd.Series(False, index=days.index), 0
    for d, any_ob in days.items():
        run = 0 if any_ob else run + 1
        bad.loc[d] = run >= P["exercise_interval_days"]
    return df.date.map(bad).fillna(False)

RULES = {"BMP01_ExcessiveTransferFrequency": bmp01,
         "BMP02_UnattendedHourTransfer": bmp02,
         "BMP03_ProlongedOnBattery": bmp03,
         "BMP04_PowerQualityBurst": bmp04,
         "BMP05_AlarmTransfer": bmp05,
         "BMP06_MissingExercise": bmp06}

fired = {}
for name, fn in RULES.items():
    try:
        fired[name] = df.index[fn().fillna(False).astype(bool)].tolist()
    except Exception as e:
        print(f"  {name}: engine error {e}"); fired[name] = []

# ---------- ML alerts (same protocol as Kaggle notebook) ----------
TARGET = "target_on_battery_next_6h"
X = df.drop(columns=[TARGET, "timestamp_utc", "timestamp_local_plus10", "date"]).values
y = df[TARGET].values
flag = np.zeros(len(df), bool)
for tr, te in TimeSeriesSplit(n_splits=5).split(X):
    mdl = LogisticRegression(max_iter=2000, class_weight="balanced").fit(X[tr], y[tr])
    p = mdl.predict_proba(X[te])[:, 1]
    budget = max(int(round(0.015 * len(te))), 1)
    thr = np.quantile(p, 1 - budget / len(te))
    flag[te] = p >= thr
print(f"ML: PR-AUC protocol per notebook; flagged hours: {flag.sum()}")

# ---------- day-level alignment ----------
bmp_days = set()
for name, idxs in fired.items():
    bmp_days |= set(df.loc[idxs, "date"])
    print(f"  {name}: {len(idxs)} hours, {len(set(df.loc[idxs,'date']))} days")
ml_days = set(df.loc[flag, "date"])
all_days = set(df.date)

conc = bmp_days & ml_days
ponly = bmp_days - ml_days
monly = ml_days - bmp_days
print("\n=== DAY-LEVEL ALIGNMENT (10-week window) ===")
print(f"days total:            {len(all_days)}")
print(f"BMP-fired days:        {len(bmp_days)} ({100*len(bmp_days)/len(all_days):.0f}%)")
print(f"model-flagged days:    {len(ml_days)} ({100*len(ml_days)/len(all_days):.0f}%)")
print(f"concordant:            {len(conc)}")
print(f"practice-only:         {len(ponly)}  ({100*len(ponly)/max(len(bmp_days),1):.0f}% of BMP days invisible to the model)")
print(f"model-only:            {len(monly)}  ({100*len(monly)/max(len(ml_days),1):.0f}% of model days not covered by BMPs)")
jaccard = len(conc) / max(len(bmp_days | ml_days), 1)
print(f"Jaccard(BMP, ML):      {jaccard:.3f}")

out = {"params": P,
       "rule_hours": {k: len(v) for k, v in fired.items()},
       "rule_days": {k: len(set(df.loc[v, 'date'])) for k, v in fired.items()},
       "ml_flagged_hours": int(flag.sum()),
       "days_total": len(all_days), "bmp_days": len(bmp_days), "ml_days": len(ml_days),
       "concordant": len(conc), "practice_only": len(ponly), "model_only": len(monly),
       "jaccard": round(jaccard, 3)}
os.makedirs(os.path.join(HERE, "..", "generated"), exist_ok=True)
with open(os.path.join(HERE, "..", "generated", "alignment.json"), "w") as f:
    json.dump(out, f, indent=1)
print("\nwrote generated/alignment.json")
