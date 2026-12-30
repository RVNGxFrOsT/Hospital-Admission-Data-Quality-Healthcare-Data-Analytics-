import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
from analysis_utils import (cramers_v, correlation_ratio, bootstrap_ci, tost_welch, min_detectable_effect,
                            benford_expected, first_digit, dq_checks)
from cleaning import clean, load_raw

RNG = np.random.default_rng(0)

def test_cramers_v_identical_and_independent():
    a = pd.Series(RNG.choice(list("abc"), 6000))
    assert cramers_v(a, a) > 0.95
    b = pd.Series(RNG.choice(list("xyz"), 6000))
    assert cramers_v(a, b) < 0.03          # bias-corrected V of independent variables is ~0

def test_correlation_ratio_extremes():
    g = pd.Series(RNG.choice(list("abc"), 6000))
    determined = g.map({"a": 1.0, "b": 5.0, "c": 9.0})
    assert correlation_ratio(g, determined) == pytest.approx(1.0)
    assert correlation_ratio(g, pd.Series(RNG.normal(size=6000))) < 0.05

def test_bootstrap_ci_is_reproducible_and_sensible():
    x = RNG.normal(10, 2, 2000)
    est, lo, hi, boots = bootstrap_ci(x, np.mean, n_boot=400, seed=1)
    est2, lo2, hi2, _ = bootstrap_ci(x, np.mean, n_boot=400, seed=1)
    assert (lo, hi) == (lo2, hi2) and lo < est < hi and len(boots) == 400
    se = 2 / np.sqrt(2000)
    assert (hi - lo) == pytest.approx(2 * 1.96 * se, rel=0.25)

def test_tost_detects_equivalence_and_difference():
    a, b = RNG.normal(100, 10, 5000), RNG.normal(100, 10, 5000)
    assert tost_welch(a, b, margin=3)[3] < 0.05            # same means, margin well above noise: equivalent
    c = RNG.normal(106, 10, 5000)
    assert tost_welch(a, c, margin=3)[3] > 0.5             # true gap of 6 exceeds the margin: not equivalent

def test_min_detectable_effect_matches_formula():
    # (z_alpha/2 + z_power) * sd * sqrt(2/n) with z = 1.959964 + 0.841621
    assert min_detectable_effect(100, 1.0) == pytest.approx(0.3962, abs=1e-3)
    assert min_detectable_effect(400, 1.0) == pytest.approx(min_detectable_effect(100, 1.0) / 2, rel=1e-9)

def test_benford_and_first_digit():
    b = benford_expected()
    assert b.sum() == pytest.approx(1.0) and b[1] == pytest.approx(0.30103, abs=1e-4)
    assert first_digit(pd.Series([123.0, -45.6, 0.0789, 9.0])).tolist() == [1, 4, 7, 9]

@pytest.fixture(scope="module")
def raw_clean():
    raw = load_raw(); d, _ = clean(raw); return raw, d

def test_dq_checks_improve_after_cleaning(raw_clean):
    raw, d = raw_clean
    t = dq_checks(raw, d)
    assert len(t) == 10 and t.clean.mean() > t.raw.mean() + 20
    row = t.set_index("check")
    assert row.loc["Not an exact duplicate row", "raw"] == pytest.approx(100 * (1 - 534 / 55500), abs=0.01)
    assert row.loc["Billing amount not negative", "clean"] == pytest.approx(100 * (1 - 96 / 50000), abs=0.01)
    assert (t.clean >= 99.8).all()
