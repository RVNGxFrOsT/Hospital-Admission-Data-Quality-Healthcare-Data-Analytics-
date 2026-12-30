"""Reusable statistical helpers for notebooks 01-05 (tested in tests/test_analysis_utils.py)."""
import numpy as np
import pandas as pd
from scipy import stats

def cramers_v(a: pd.Series, b: pd.Series, bias_correction: bool = True) -> float:
    """Cramér's V association between two categorical series (0 = none, 1 = perfect)."""
    t = pd.crosstab(a, b)
    chi2 = stats.chi2_contingency(t, correction=False)[0]
    n = t.values.sum(); r, k = t.shape
    phi2 = chi2 / n
    if bias_correction:                       # Bergsma (2013) bias correction
        phi2 = max(0.0, phi2 - (k - 1) * (r - 1) / (n - 1))
        r -= (r - 1) ** 2 / (n - 1); k -= (k - 1) ** 2 / (n - 1)
    return float(np.sqrt(phi2 / max(1e-12, min(k - 1, r - 1))))

def correlation_ratio(cat: pd.Series, num: pd.Series) -> float:
    """Eta: share of numeric variance explained by a categorical grouping (sqrt of eta-squared)."""
    g = num.groupby(cat)
    ss_between = (g.count() * (g.mean() - num.mean()) ** 2).sum()
    return float(np.sqrt(ss_between / ((num - num.mean()) ** 2).sum()))

def bootstrap_ci(x, stat=np.mean, n_boot=1000, level=0.95, seed=42):
    """Percentile bootstrap interval for any statistic of a 1-D sample.
    Resamples one replicate at a time so memory stays small even for 50,000 rows."""
    x = np.asarray(x); rng = np.random.default_rng(seed); n = len(x)
    boots = np.fromiter((stat(x[rng.integers(0, n, n)]) for _ in range(n_boot)), dtype=float, count=n_boot)
    lo, hi = np.percentile(boots, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return float(stat(x)), float(lo), float(hi), boots

def tost_welch(a, b, margin):
    """Two one-sided tests: are the means of a and b equivalent within +/- margin?
    Returns (difference, 90% CI low, 90% CI high, p_tost). p_tost < 0.05 => equivalent."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    diff = a.mean() - b.mean()
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = np.sqrt(va + vb)
    dof = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    p_lower = 1 - stats.t.cdf((diff + margin) / se, dof)      # H0: diff <= -margin
    p_upper = stats.t.cdf((diff - margin) / se, dof)          # H0: diff >= +margin
    h = stats.t.ppf(0.95, dof) * se
    return float(diff), float(diff - h), float(diff + h), float(max(p_lower, p_upper))

def min_detectable_effect(n_per_group, sd, alpha=0.05, power=0.8):
    """Smallest true mean difference a two-sample test can detect (normal approximation)."""
    z = stats.norm.ppf(1 - alpha / 2) + stats.norm.ppf(power)
    return float(z * sd * np.sqrt(2 / n_per_group))

def benford_expected():
    """Expected first-digit shares under Benford's law."""
    d = np.arange(1, 10)
    return pd.Series(np.log10(1 + 1 / d), index=d)

def first_digit(s: pd.Series) -> pd.Series:
    """Leading non-zero digit of the absolute value of each number."""
    return s.abs().astype(str).str.replace(r"[^0-9]", "", regex=True).str.lstrip("0").str[0].astype(int)

def dq_checks(raw: pd.DataFrame, d: pd.DataFrame) -> pd.DataFrame:
    """Pass rate (share of rows or cells) for ten data-quality checks, raw vs cleaned."""
    r_adm = pd.to_datetime(raw["Date of Admission"], format="%m/%d/%Y")
    r_dis = pd.to_datetime(raw["Discharge Date"], format="%m/%d/%Y")
    r_los = (r_dis - r_adm).dt.days
    key = [c for c in raw.columns if c != "Age"]
    odd_hosp = r"^\s*and\s|,\s*$|\sand\s*$|^\s*,"
    rows = [
        ("Completeness", "No missing values", 1 - raw.isna().to_numpy().mean(), 1 - d.isna().to_numpy().mean()),
        ("Uniqueness", "Not an exact duplicate row", 1 - raw.duplicated().mean(), 1.0),
        ("Uniqueness", "Not an age-only copy", 1 - raw.drop_duplicates().duplicated(key).sum() / len(raw), 1.0),
        ("Validity", "Dates stored as dates", 0.0, 1.0),
        ("Validity", "Discharge not before admission", (r_dis >= r_adm).mean(), (d.discharge_date >= d.admission_date).mean()),
        ("Validity", "Stay length 1-30 days", r_los.between(1, 30).mean(), d.los_days.between(1, 30).mean()),
        ("Validity", "Billing amount not negative", (raw["Billing Amount"] >= 0).mean(), (d.billing_amount >= 0).mean()),
        ("Consistency", "Hospital name free of stray commas / 'and'", 1 - raw["Hospital"].str.contains(odd_hosp, case=False, regex=True).mean(),
         1 - d["hospital"].str.contains(odd_hosp, case=False, regex=True).mean()),
        ("Privacy", "No direct patient identifier (name)", 0.0, 1.0),
        ("Accuracy", "Age plausible (0-120)", raw["Age"].between(0, 120).mean(), d.age.between(0, 120).mean()),
    ]
    out = pd.DataFrame(rows, columns=["dimension", "check", "raw", "clean"])
    out[["raw", "clean"]] *= 100
    return out
