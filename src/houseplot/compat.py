"""The names the three old style files export today, so that each old file can become
`from houseplot.compat import *` without touching a notebook.

Old files: three project style modules (a plot_style.py with COLORS and apply_house_style, a plot_style.py with the
palette, roles and set_paper_style, and a style module with the model-family shades), plus the style constants of a
reaction-path module. Behaviour notes:
  COLORS         the old values: hse06/pbe are the LEGACY hexes (old figures reproduce); the roles "functional" use the palette.
  set_style()    the notebook style WITH outlined patches (what two of the old modules set); the reaction-path set_style does
                 not set them, hp.set_style() does not either unless outlined_patches=True.
  save(...)      old signature; without a caption it warns once and still saves.
"""
import warnings
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from cycler import cycler

from . import elements, palette
from . import style as _style
from .legacy import ATOM_RADII_PLOT_ATOMS, FUNCTIONAL_LEGACY
from .palette import (AQUA, BLUE, DARK_BLUE, DARK_ORANGE, GRID, INK, INK2, LIGHT, LIGHT_BLUE, LIGHT_ORANGE,
                      LIGHT_VIOLET, MID_BLUE, MUTED, NOT_CONVERGED_FILL, ORANGE, SURFACE, VIOLET)
from .figure import save as _save
from .roles import role
from .style import PAPER_RC, apply_house_style, finish

# CONFIG ---------------------------------------------------------------------------------------------------------------
MISSING_CAPTION = "NO CAPTION (saved through houseplot.compat.save without one)"

COLORS = {**FUNCTIONAL_LEGACY, "reference": INK, "accent": AQUA, "neutral": palette.NEUTRAL, "warn": palette.WARN, "edge": INK}
MODEL_COLORS = {k: role("model", k) for k in ("foundation", "round 1", "round 2", "ACE", "reference")}
PAPER_COLORS = {k: role("paper", k) for k in ("foundation", "fine-tuned", "fine-tuned, no H data", "setting", "setting2")}
ELEMENT_COLORS = {"Au": elements.DEFAULTS["Au"].fill, "Pd": elements.DEFAULTS["Pd"].fill,
                  "H": elements.VARIANTS["h_light"]["H"].fill}
ATOM_RADII = dict(ATOM_RADII_PLOT_ATOMS)

# style constants of the old reaction-path module
METAL_STYLE = {m: (elements.DEFAULTS[m].fill, elements.DEFAULTS[m].edge) for m in ("Cu", "Pd")}
CU_COLOR, CU_EDGE, H_COLOR = elements.DEFAULTS["Cu"].fill, elements.DEFAULTS["Cu"].edge, elements.DEFAULTS["H"].fill
R_CU, R_H = 1.28, 0.42                                   # radii of the flat reaction-path drawings
XL_HEIGHT, YL_E = "H$_2$ height above the top metal layer (Å)", "E − E(adsorbed pair) (eV)"

_warned = False


def set_style() -> None:
    _style.set_style("notebook", outlined_patches=True)


def set_paper_style() -> None:
    _style.set_style("paper")


def save(fig, name, folder, caption=None):
    """Old signature. Without a caption: warns once, still saves (with a placeholder caption file)."""
    global _warned
    if caption is None or not str(caption).strip():
        if not _warned:
            warnings.warn("figure saved without a caption; pass caption=... (houseplot.save requires it)", stacklevel=2)
            _warned = True
        caption = MISSING_CAPTION
    return _save(fig, name, folder, caption=caption)


__all__ = ["Path", "mpl", "plt", "cycler", "apply_house_style", "finish", "set_style", "set_paper_style", "save",
           "PAPER_RC", "COLORS", "MODEL_COLORS", "PAPER_COLORS", "ELEMENT_COLORS", "ATOM_RADII",
           "BLUE", "ORANGE", "AQUA", "VIOLET", "INK", "INK2", "MUTED", "LIGHT", "GRID", "SURFACE",
           "LIGHT_BLUE", "LIGHT_ORANGE", "LIGHT_VIOLET", "MID_BLUE", "DARK_BLUE", "DARK_ORANGE", "NOT_CONVERGED_FILL",
           "METAL_STYLE", "CU_COLOR", "CU_EDGE", "H_COLOR", "R_CU", "R_H", "XL_HEIGHT", "YL_E", "role"]
