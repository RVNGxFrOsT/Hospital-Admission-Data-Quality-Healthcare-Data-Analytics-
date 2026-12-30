"""Two report-only figures: the project workflow diagram and the executive dashboard (six small multiples).
Run directly (python python/report_figures.py) or imported by build_report.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import viz
from viz import PAL
from cleaning import load_raw, clean, daily_census
from analysis_utils import dq_checks

def workflow():
    viz.setup()
    steps = [("Raw file", "55,500 rows\n15 columns", PAL["slate"]), ("00 Understand", "profile, keys,\ncoverage", PAL["navy"]),
             ("01 Clean", "6 rules,\n−5,500 rows", PAL["coral"]), ("02 Explore", "time, census,\nsegments", PAL["teal"]),
             ("03 Statistics", "11 tests,\neffect sizes", PAL["amber"]), ("04 SQL", "DuckDB + MySQL,\nreconciled", PAL["navy"]),
             ("05 Advanced", "bootstrap, TOST,\nML, time series", PAL["teal"]), ("Deliver", "report, deck,\nPower BI", PAL["slate"])]
    fig, ax = plt.subplots(figsize=(14, 2.9)); ax.set_xlim(0, 14); ax.set_ylim(0, 2.9); ax.axis("off")
    w, gap = 1.46, .24
    for i, (t, s, c) in enumerate(steps):
        x = .05 + i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, .5), w, 1.9, boxstyle="round,pad=0.02,rounding_size=.12", fc="white", ec=c, lw=2.4))
        ax.add_patch(FancyBboxPatch((x, 1.78), w, .62, boxstyle="round,pad=0.02,rounding_size=.12", fc=c, ec=c))
        ax.text(x + w / 2, 2.09, t, ha="center", va="center", color="white", fontsize=12.5, fontweight="bold")
        ax.text(x + w / 2, 1.1, s, ha="center", va="center", fontsize=11, color=PAL["ink"], linespacing=1.4)
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x + w + .02, 1.45), (x + w + gap - .02, 1.45), arrowstyle="-|>", mutation_scale=16, color=PAL["slate"], lw=2))
    ax.text(.05, .12, "Raw data is never modified: every cleaning rule lives in code (Python and SQL) and is validated by tests and a Python-vs-SQL reconciliation.", fontsize=10.5, color=PAL["slate"])
    viz.save(fig, "80_project_workflow")

def dashboard():
    viz.setup()
    raw = load_raw(); d, a = clean(raw); c = daily_census(d)
    fig, ax = plt.subplots(2, 3, figsize=(15, 7.6))
    # 1 composition of raw rows
    ax0 = ax[0, 0]; parts = [("Clean admissions", len(d), PAL["navy"]), ("Age-only copies", a["r2_age_conflict_duplicates"], PAL["coral"]), ("Exact copies", a["r1_exact_duplicates"], PAL["amber"])]
    left = 0
    for n, v, col in parts:
        ax0.barh([0], [v], left=left, color=col, height=.5); left += v
    ax0.text(len(d) / 2, 0, f"{len(d):,}", color="white", ha="center", va="center", fontsize=15, fontweight="bold")
    ax0.set_xlim(0, len(raw) * 1.02); ax0.set_ylim(-.45, .45); ax0.set_yticks([]); ax0.grid(False); ax0.spines["left"].set_visible(False)
    ax0.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: f"{v/1000:.0f}k"))
    ax0.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c_) for _, _, c_ in parts], labels=[f"{n} ({v:,})" for n, v, _ in parts], loc="upper center", ncol=1, fontsize=10.5, bbox_to_anchor=(.5, -.2))
    ax0.set_title("11% of raw rows are surplus copies", loc="left", fontsize=13)
    # 2 quality by dimension
    ax1 = ax[0, 1]; sc = dq_checks(raw, d).groupby("dimension")[["raw", "clean"]].mean().sort_values("raw"); y = np.arange(len(sc))
    ax1.barh(y + .18, sc.raw, .34, color=PAL["coral"], label="Raw"); ax1.barh(y - .18, sc.clean, .34, color=PAL["navy"], label="Clean")
    ax1.set_yticks(y); ax1.set_yticklabels(sc.index); ax1.set_xlim(0, 108); ax1.legend(loc="upper center", ncol=2, fontsize=10.5, bbox_to_anchor=(.5, -.2)); ax1.set_xlabel("Average pass rate (%)")
    ax1.set_title("Quality score 76% → 99.98%", loc="left", fontsize=13)
    # 3 monthly admissions per day
    ax2 = ax[0, 2]; m = d[(d.admission_date >= "2019-06-01") & (d.admission_date < "2024-05-01")].set_index("admission_date").resample("MS").size(); m = m / m.index.days_in_month
    ax2.plot(m.index, m.values, color=PAL["sky"], lw=1.4); ax2.plot(m.index, m.rolling(6, center=True).mean(), color=PAL["navy"], lw=2.8); ax2.set_ylim(0, 35); ax2.set_ylabel("Admissions per day")
    ax2.set_title("Volume is flat at about 27 a day", loc="left", fontsize=13)
    # 4 census
    ax3 = ax[1, 0]; ax3.plot(c.index, c.values, color=PAL["sky"], lw=.7); ax3.plot(c.index, c.rolling(30, center=True).mean(), color=PAL["navy"], lw=2.4); ax3.axhline(c.mean(), color=PAL["coral"], ls="--", lw=1.4)
    ax3.set_ylim(250, 530); ax3.set_ylabel("Patients in hospital"); ax3.set_title(f"Census averages {c.mean():.0f}, peaks at {c.max()}", loc="left", fontsize=13)
    # 5 effect sizes
    ax4 = ax[1, 1]; t = pd.read_csv(viz.ROOT / "reports" / "statistical_tests.csv"); small = {"epsilon²": .01, "Cramér's V": .10, "rho": .10}
    t["pct"] = t.effect_size.abs() / t.effect_measure.map(small) * 100; t = t.sort_values("pct")
    ax4.hlines(range(len(t)), 0, t.pct, color=PAL["sky"], lw=3); ax4.scatter(t.pct, range(len(t)), color=PAL["navy"], s=45, zorder=3); ax4.axvline(100, color=PAL["coral"], ls="--", lw=1.5)
    ax4.set_yticks([]); ax4.set_xlim(0, 112); ax4.set_xlabel('Effect size, % of a "small" effect'); ax4.text(98, 0.2, "small", color=PAL["coral"], ha="right", fontsize=10)
    ax4.set_title("11 segment tests: none matters", loc="left", fontsize=13)
    # 6 model AUC
    ax5 = ax[1, 2]; au = pd.read_csv(viz.ROOT / "reports" / "advanced_model_auc.csv"); gb = au[au.model == "Gradient boosting"].reset_index(drop=True)
    ax5.axhline(.5, color=PAL["coral"], ls="--", lw=1.5); ax5.errorbar(range(len(gb)), gb.auc, yerr=1.96 * gb.sd, fmt="o", color=PAL["navy"], ecolor=PAL["sky"], elinewidth=4, capsize=6, markersize=10)
    ax5.set_xticks(range(len(gb))); ax5.set_xticklabels([x.replace(" (", "\n(").replace(" test result", "\ntest result") for x in gb.target], fontsize=10); ax5.set_xlim(-.5, len(gb) - .5); ax5.set_ylim(.4, .65); ax5.set_ylabel("Cross-validated AUC")
    ax5.text(-.45, .465, "coin flip (0.50)", color=PAL["coral"], ha="left", fontsize=10); ax5.set_title("Machine learning finds nothing", loc="left", fontsize=13)
    fig.tight_layout(h_pad=2.2, w_pad=2.4); viz.save(fig, "81_executive_dashboard")

if __name__ == "__main__":
    workflow(); dashboard()
