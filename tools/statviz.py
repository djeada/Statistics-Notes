"""Shared Matplotlib style for every figure in the notes.

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    from statviz import C, save, use_style

    use_style()
    fig, ax = plt.subplots()
    ax.plot(x, y, color=C.blue, label="exact")
    save(fig, __file__, "sketch")   # scripts/<unit>/<note>.py -> assets/<unit>/<note>_sketch.svg

Colour roles stay the same everywhere, so a reader learns them once:
blue = the data or the first group, orange = the model, the estimate or the second group,
aqua = a third group, violet = a fourth, red = error, rejection or failure,
gray = the null model, construction lines and references.
"""

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap


class C:
    blue = "#257de0"
    orange = "#f47230"
    aqua = "#00b894"
    yellow = "#f2a600"
    violet = "#6a4ce2"
    green = "#008a17"
    red = "#ec4647"
    ink = "#191919"
    gray = "#666666"
    light = "#d9d9d9"


# One-hue ramp for contours, heatmaps and iteration order (light = small/early).
BLUES = LinearSegmentedColormap.from_list(
    "statviz_blues", ["#eef6ff", "#9dc8f7", "#338ced", "#1757ac", "#0e3d7e"]
)
# Diverging map for signed quantities; use it with symmetric limits.
DIVERGING = LinearSegmentedColormap.from_list(
    "statviz_diverging", ["#1757ac", "#84b9f3", "#f0f0f0", "#f3a09f", "#c02b2c"]
)


def use_style():
    mpl.rcParams.update(
        {
            "figure.figsize": (7.2, 4.4),
            "figure.dpi": 100,
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "font.size": 11,
            "axes.titlesize": 12.5,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.titlepad": 10,
            "axes.labelcolor": C.gray,
            "axes.edgecolor": "#b5b5b5",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "axes.prop_cycle": mpl.cycler(color=[C.blue, C.orange, C.aqua, C.violet, C.red, C.gray]),
            "grid.color": "#ebebeb",
            "grid.linewidth": 0.8,
            "xtick.color": C.gray,
            "ytick.color": C.gray,
            "lines.linewidth": 2,
            "lines.markersize": 7,
            "legend.frameon": False,
            "mathtext.fontset": "cm",
            # Outlined text renders identically on GitHub, the website and in print.
            "svg.fonttype": "path",
            "svg.hashsalt": "statistics-notes",
        }
    )


def save(fig, script, name):
    """Save the figure as assets/<unit>/<script name>_<name>.svg (or .png) and close it."""
    script = Path(script).resolve()
    root = Path(__file__).resolve().parent.parent
    suffix = "" if name.endswith((".svg", ".png")) else ".svg"
    out = root / "assets" / script.parent.name / f"{script.stem}_{name}{suffix}"
    out.parent.mkdir(parents=True, exist_ok=True)
    metadata = {"Date": None} if out.suffix == ".svg" else None
    fig.savefig(out, bbox_inches="tight", dpi=160, metadata=metadata)
    plt.close(fig)
    return out
