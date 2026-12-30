"""Reproducible cleaning rules. The raw file is read only and never overwritten."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/healthcare_dataset.csv"
OUT = ROOT / "data/processed"
CENSUS_WARMUP_DAYS = 30  # longest observed stay

def load_raw(path=RAW):
    return pd.read_csv(path)

def clean_hospital(s: pd.Series) -> pd.Series:
    """Trim stray commas and dangling 'and'. Word order is never changed."""
    out = s.str.strip().str.strip(",").str.strip()
    out = out.str.replace(r"^(?:and\s+)+|(?:\s+and)+$", "", regex=True, case=False)
    return out.str.strip(" ,")

def round_half_up(s: pd.Series) -> pd.Series:
    """2 dp, halves away from zero, to match MySQL ROUND on DECIMAL."""
    return np.sign(s) * np.floor(s.abs() * 100 + 0.5 + 1e-7) / 100

def clean(raw: pd.DataFrame):
    """Return (clean frame, audit dict)."""
    audit = {"raw_rows": len(raw)}
    d = raw.drop_duplicates().copy()                       # R1 exact copies
    audit["r1_exact_duplicates"] = len(raw) - len(d)

    key = [c for c in d.columns if c != "Age"]             # R2 same record, Age differs
    d["age_conflict"] = d.duplicated(key, keep=False).astype(int)
    before = len(d)
    d = d.drop_duplicates(subset=key, keep="first")        # first in file order (arbitrary)
    audit["r2_age_conflict_duplicates"] = before - len(d)

    d.columns = [c.lower().replace(" ", "_") for c in d.columns]
    d = d.rename(columns={"date_of_admission": "admission_date"})
    for c in ["admission_date", "discharge_date"]:         # R3 text to dates (M/D/YYYY)
        d[c] = pd.to_datetime(d[c], format="%m/%d/%Y")

    fixed = clean_hospital(d["hospital"])                  # R4 hospital text
    audit["r4_hospital_names_fixed"] = int((fixed != d["hospital"]).sum())
    d["hospital"] = fixed
    d = d.drop(columns="name")                             # R5 data minimisation

    d["billing_amount"] = round_half_up(d["billing_amount"])
    d["billing_exception"] = (d["billing_amount"] < 0).astype(int)  # R6 flag, keep
    d["los_days"] = (d["discharge_date"] - d["admission_date"]).dt.days
    p75 = d["los_days"].quantile(0.75)
    d["long_stay"] = (d["los_days"] > p75).astype(int)
    d["age_band"] = pd.cut(d["age"], [12, 17, 29, 44, 59, 74, 200],
                           labels=["13-17", "18-29", "30-44", "45-59", "60-74", "75+"]).astype(str)
    d.insert(0, "encounter_id", range(1, len(d) + 1))
    audit.update(clean_rows=len(d), negative_bills=int(d["billing_exception"].sum()),
                 age_conflict_kept=int(d["age_conflict"].sum()), long_stay_threshold=float(p75))
    return d, audit

def daily_census(d: pd.DataFrame) -> pd.Series:
    """Patients in hospital per day (admission <= day < discharge), warm-up removed."""
    days = pd.date_range(d.admission_date.min(), d.discharge_date.max())
    change = (d.admission_date.value_counts().reindex(days, fill_value=0)
              - d.discharge_date.value_counts().reindex(days, fill_value=0))
    start = d.admission_date.min() + pd.Timedelta(days=CENSUS_WARMUP_DAYS)
    return change.cumsum().loc[start:d.admission_date.max()]

def kpis(d: pd.DataFrame) -> dict:
    return {
        "admissions": len(d),
        "avg_los": d.los_days.mean(),
        "net_billing": d.billing_amount.sum(),
        "avg_billing": d.billing_amount.mean(),
        "median_billing": d.billing_amount.median(),
        "billing_per_day": d.billing_amount.sum() / d.los_days.sum(),
        "avg_daily_census": daily_census(d).mean(),
        "peak_daily_census": int(daily_census(d).max()),
        "emergency_share_pct": 100 * (d.admission_type == "Emergency").mean(),
        "abnormal_share_pct": 100 * (d.test_results == "Abnormal").mean(),
        "long_stay_share_pct": 100 * d.long_stay.mean(),
        "negative_billing_rate_pct": 100 * d.billing_exception.mean(),
    }
