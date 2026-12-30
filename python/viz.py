"""Shared chart style for notebooks and the PDF report: one palette, one font, readable sizes."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = Path(__file__).resolve().parents[1]
VIS = ROOT / "visuals"

PAL = dict(navy="#14507A", teal="#1B998B", amber="#E9A23B", coral="#D1495B",
           sky="#7FB7D9", slate="#5B6770", light="#C9D1D9", ink="#1F2933", grid="#E6EAEE")
CAT = [PAL["navy"], PAL["teal"], PAL["amber"], PAL["coral"], PAL["sky"], PAL["slate"]]
SEQ = mpl.colors.LinearSegmentedColormap.from_list("seq", ["#F3F7FA", "#7FB7D9", "#14507A"])
DIV = mpl.colors.LinearSegmentedColormap.from_list("div", ["#D1495B", "#F7F7F7", "#14507A"])

def setup():
    """Register Carlito (a Calibri-metric font) when present; fall back to DejaVu Sans."""
    for f in Path("/usr/share/fonts/truetype/crosextra").glob("Carlito-*.ttf"):
        fm.fontManager.addfont(str(f))
    family = "Carlito" if any(f.name == "Carlito" for f in fm.fontManager.ttflist) else "DejaVu Sans"
    plt.rcParams.update({
        "font.family": family, "font.size": 11.5, "axes.titlesize": 14, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.labelsize": 11.5, "axes.labelcolor": PAL["ink"],
        "xtick.labelsize": 10.5, "ytick.labelsize": 10.5, "legend.fontsize": 10.5,
        "legend.frameon": False, "text.color": PAL["ink"], "axes.edgecolor": PAL["slate"],
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.color": PAL["grid"], "grid.linewidth": 0.8, "axes.axisbelow": True,
        "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white",
        "axes.prop_cycle": mpl.cycler(color=CAT),
    })
    return family

def headline(ax, title, subtitle=None):
    """Left-aligned bold title with an optional grey sub-title line."""
    ax.set_title(title, loc="left", pad=22 if subtitle else 8)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=10.5, color=PAL["slate"], va="bottom")

def save(fig, name, show=True):
    """Write visuals/<name>.png at 200 dpi (report quality) and optionally display it."""
    VIS.mkdir(exist_ok=True)
    fig.savefig(VIS / f"{name}.png")
    if show:
        plt.show()
    plt.close(fig)

def source_note(fig, text="Synthetic data · cleaned admissions, n = 50,000", y=-0.02):
    fig.text(0.01, y, text, fontsize=8.5, color=PAL["slate"], ha="left", va="top")
