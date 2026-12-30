"""Run: python python/run_pipeline.py"""
import json
import pandas as pd
from cleaning import OUT, ROOT, load_raw, clean, kpis, daily_census

def main():
    raw = load_raw()
    d, audit = clean(raw)
    OUT.mkdir(parents=True, exist_ok=True)
    d.to_csv(OUT / "admissions_clean.csv", index=False, date_format="%Y-%m-%d")
    daily_census(d).rename("patients").rename_axis("date").to_csv(OUT / "daily_census.csv")
    pd.DataFrame([("Exact duplicate rows removed", audit["r1_exact_duplicates"], "Removed"),
                  ("Age-conflict copies removed", audit["r2_age_conflict_duplicates"], "Removed (assumption)"),
                  ("Hospital names tidied", audit["r4_hospital_names_fixed"], "Fixed"),
                  ("Negative bills", audit["negative_bills"], "Flagged and kept")],
                 columns=["rule", "rows_affected", "action"]).to_csv(OUT / "quality_audit.csv", index=False)   # read by powerbi/power_query.m
    k = kpis(d)
    (ROOT / "reports/kpis.json").write_text(json.dumps({"audit": audit, "kpis": k}, indent=2, default=float))
    print(json.dumps(audit, indent=2)); print(pd.Series(k).round(4).to_string())

if __name__ == "__main__":
    main()
