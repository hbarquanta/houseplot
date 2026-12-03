"""The house style, rcParam for rcParam (taken over from the earlier project style modules).

    hp.set_style()                  # notebook / screen
    hp.set_style("paper")           # 8 pt text at journal column width
"""
import matplotlib as mpl
from cycler import cycler

from . import palette as P

# CONFIG ---------------------------------------------------------------------------------------------------------------
STYLE_VERSION = "houseplot-style-1"

_BASE = {      # full black box, no grid, bordered opaque square legend, serif mathtext
    "font.size": 12, "axes.titlesize": 13, "axes.labelsize": 12, "xtick.labelsize": 10, "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "axes.linewidth": 1.3, "axes.edgecolor": P.INK,
    "axes.spines.top": True, "axes.spines.right": True, "axes.spines.left": True, "axes.spines.bottom": True,
    "axes.grid": False,
    "legend.edgecolor": P.INK, "legend.framealpha": 1.0, "legend.fancybox": False,
    "mathtext.fontset": "dejavuserif", "font.family": "DejaVu Serif",
    "figure.dpi": 120, "savefig.dpi": 200, "savefig.bbox": "tight",
}
_NOTEBOOK = {   # notebook additions
    "axes.titleweight": "normal", "axes.titlelocation": "left", "legend.frameon": True, "lines.linewidth": 1.8,
    "lines.markersize": 6, "lines.markeredgecolor": P.INK, "lines.markeredgewidth": 0.9, "figure.facecolor": "white",
    "axes.facecolor": "white", "savefig.facecolor": "white",
}
OUTLINED_PATCHES = {   # optional on top of the notebook style: outlined bars
    "patch.edgecolor": P.INK, "patch.linewidth": 0.9, "patch.force_edgecolor": True, "hatch.linewidth": 0.8,
}
PAPER_RC = {   # journal column width (7.0 in two-column, 3.4 in one-column)
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
    "legend.fontsize": 7, "axes.linewidth": 0.9, "lines.linewidth": 1.0, "lines.markersize": 4,
    "lines.markeredgewidth": 0.5, "patch.linewidth": 0.7, "figure.dpi": 150,
}
VARIANTS = ("notebook", "paper")


def apply_house_style() -> None:
    """Base rcParams only (the old apply_house_style)."""
    mpl.rcParams.update(_BASE)


def set_style(variant: str = "notebook", outlined_patches: bool = False) -> None:
    """Apply the house style. "notebook" for screens and notebooks; "paper" for journal figures.
    The paper variant always has outlined patches; for the notebook variant they are off unless `outlined_patches=True`."""
    if variant not in VARIANTS:
        raise ValueError(f"variant {variant!r}: use one of {VARIANTS}")
    apply_house_style()
    mpl.rcParams["axes.prop_cycle"] = cycler(color=[P.get(n) for n in P.CYCLE])
    mpl.rcParams.update(_NOTEBOOK)
    if outlined_patches or variant == "paper":
        mpl.rcParams.update(OUTLINED_PATCHES)
    if variant == "paper":
        mpl.rcParams.update(PAPER_RC)


def _legend(ax, loc="best", **kwargs):
    """Black-bordered opaque square legend; does nothing when the axes has no labelled artists."""
    if not ax.get_legend_handles_labels()[0]:
        return None
    return ax.legend(loc=loc, **{"edgecolor": P.INK, "framealpha": 1.0, "fancybox": False, **kwargs})


legend = _legend


def finish(ax, legend=True, legend_loc="best"):
    """Per-axes bits rcParams cannot set: the box on all sides and a bordered legend (if there are labelled artists)."""
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_linewidth(_BASE["axes.linewidth"])
        s.set_edgecolor(P.INK)
    ax.grid(False)
    if legend:
        _legend(ax, loc=legend_loc)
    return ax
