"""The house style, rcParam for rcParam (taken over from the earlier project style modules).

    hp.set_style()                  # notebook / screen
    hp.set_style("paper")           # 8 pt text at journal column width
"""
import matplotlib as mpl
from cycler import cycler

from . import palette as P

# CONFIG ---------------------------------------------------------------------------------------------------------------
STYLE_VERSION = "houseplot-style-2"   # 2: STIX font, +2 pt (2026-12-08)

_BASE = {      # full black box, no grid, bordered opaque square legend, serif mathtext
    "font.size": 14, "axes.titlesize": 15, "axes.labelsize": 14, "xtick.labelsize": 12, "ytick.labelsize": 12,   # +2 pt with STIX (user 2026-12-08)
    "legend.fontsize": 12,
    "axes.linewidth": 1.3, "axes.edgecolor": P.INK,
    "axes.spines.top": True, "axes.spines.right": True, "axes.spines.left": True, "axes.spines.bottom": True,
    "axes.grid": False,
    "legend.edgecolor": P.INK, "legend.framealpha": 1.0, "legend.fancybox": False,
    "mathtext.fontset": "stix", "font.family": "STIXGeneral",   # Times-like, as in ACS/Science text (user 2026-12-08)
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
    "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,   # STIX: +1 pt
    "legend.fontsize": 8, "axes.linewidth": 0.9, "lines.linewidth": 1.0, "lines.markersize": 4,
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
    mpl.rcParams.update(rc_params(variant, outlined_patches))
    mpl.rcParams["axes.prop_cycle"] = cycler(color=[P.get(n) for n in P.CYCLE])


def rc_params(variant: str = "notebook", outlined_patches: bool = False) -> dict:
    """The rcParams that set_style(variant, outlined_patches) applies on top of matplotlib's defaults, colour cycle
    excluded (font sizes in pt, line widths in pt)."""
    if variant not in VARIANTS:
        raise ValueError(f"variant {variant!r}: use one of {VARIANTS}")
    out = {**_BASE, **_NOTEBOOK}
    if outlined_patches or variant == "paper":
        out.update(OUTLINED_PATCHES)
    if variant == "paper":
        out.update(PAPER_RC)
    return out


def _legend(target, loc="best", **kwargs):
    """Black-bordered opaque square legend on an axes or a figure. Returns None, drawing nothing, when an axes has no
    labelled artists and no `handles` are given; a figure legend is always drawn (it collects from all axes)."""
    if "handles" not in kwargs and hasattr(target, "get_legend_handles_labels") and not target.get_legend_handles_labels()[0]:
        return None
    return target.legend(loc=loc, **{"edgecolor": P.INK, "framealpha": 1.0, "fancybox": False, **kwargs})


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
