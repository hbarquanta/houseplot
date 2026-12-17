"""ONE element table (fill colour, edge colour, radius) for 2D drawings and OVITO renders.

    from houseplot import elements
    elements.get("Cu").fill
    elements.use("h_light")        # the light H of the older cluster renders
    elements.use()                 # back to the defaults

Source of each value is named next to it. Pd is the blue #3f7fbf of the cluster renders (chosen 2026-11-14, confirmed
2026-12-03 after a side-by-side comparison with the older grey-blue, which now lives only in legacy.py). H defaults to
the value of the slab drawings, "h_light" is the one of the older cluster renders.
Radii: the OVITO predefined radius per element name. Rule found by comparing the old cluster render radii
(Au 1.44, Pd 1.37, H 0.46) with OVITO's own values (identical, checked 2026-11-14 by importing a file with these
types in OVITO 3.17.2) and with ase.data.covalent_radii (Au 1.36, Pd 1.39, H 0.31: not the rule). OVITO's own value for
Cu is 1.28 (also equal to the radius R_CU of the slab drawings) and for O 0.74, applied here.
"""
from collections import namedtuple

from . import palette as P

Element = namedtuple("Element", "fill edge radius alpha")

# CONFIG ---------------------------------------------------------------------------------------------------------------
# Au, H (cluster renders): fill from the ELEMENT_COLORS of the cluster renders; the sources give no edge for them, so
#   edge = INK (the edge of H in the slab drawings), an assumption.
DEFAULTS = {
    "Au": Element("#e3b341", P.INK, 1.44, 1.0),        # cluster renders ELEMENT_COLORS; OVITO radius
    "Pd": Element("#3f7fbf", P.INK, 1.37, 1.0),        # cluster renders ELEMENT_COLORS, chosen 2026-11-14 (edge assumed INK); OVITO radius
    "H": Element("#d9d8d4", P.INK, 0.46, 1.0),         # slab drawings H_COLOR with INK edge; OVITO radius
    "Cu": Element("#c88033", "#7a4d1c", 1.28, 1.0),    # slab drawings METAL_STYLE / COL; OVITO radius
    "O": Element("#e34948", "#7a1f1f", 0.74, 0.65),    # slab drawings COL (fill, edge, alpha); OVITO radius
    "C": Element("#909090", P.INK, 0.77, 1.0),         # OVITO 3.17.2 default colour (0.565, 0.565, 0.565) and radius (checked 2026-11-24); edge INK as for Au, H
    "Pt": Element("#e6d9ad", P.INK, 1.39, 1.0),        # OVITO 3.17.2 default colour (0.90, 0.85, 0.68) and radius (read 2026-12-17 with load_defaults; the same read gives Cu #c88033 / 1.28 as above); edge INK as for Au
}
VARIANTS = {
    "h_light": {"H": Element("#f4f4f4", P.INK, 0.46, 1.0)},     # older cluster renders ELEMENT_COLORS
}

# Radii of atoms in FLAT 2D drawings (matplotlib circles), in Angstrom of the drawing. They are drawing scales, smaller
# than the OVITO radii above so neighbours do not hide each other. Values as used in the slab drawings (moved here 2026-11-14):
#   path      reaction-path views: every surface metal 1.28, H 0.30
#   slab_map  slab top view / sphere maps;  slab_side, slab_top  slab side and top drawings
DRAW_2D = {
    "path": {"metal": 1.28, "H": 0.30},   # H 0.30: two H at the H2 bond (0.74 A) do not overlap (user 2026-12-08)
    "slab_map": {"Cu": 1.0, "O": 0.65},
    "slab_side": {"Cu": 0.78, "O": 0.5},
    "slab_top": {"Cu": 0.85, "O": 0.55},
}

DATA_COLOUR_MAX_LUMINANCE = 0.75      # fills lighter than this are not readable as a line on white

_active = dict(DEFAULTS)


class UnknownElementError(LookupError):
    """An element has no entry in the table (no silent defaults)."""


def use(*variants: str) -> None:
    """Select element variants by name (VARIANTS); no argument resets to the defaults."""
    table = dict(DEFAULTS)
    for v in variants:
        if v not in VARIANTS:
            raise KeyError(f"unknown element variant {v!r}; known: {', '.join(VARIANTS)}")
        table.update(VARIANTS[v])
    _active.clear()
    _active.update(table)


def get(symbol: str) -> Element:
    try:
        return _active[symbol]
    except KeyError:
        raise UnknownElementError(f"element {symbol!r} has no entry in houseplot.elements (known: "
                                  f"{', '.join(DEFAULTS)}); add colour, edge and radius with their source") from None


def draw_radius(kind: str, symbol: str) -> float:
    """Radius of `symbol` in the flat 2D drawing `kind` (DRAW_2D); "metal" is the entry for any surface metal."""
    try:
        table = DRAW_2D[kind]
    except KeyError:
        raise KeyError(f"unknown 2D drawing kind {kind!r}; known: {', '.join(DRAW_2D)}") from None
    if symbol in table:
        return table[symbol]
    if "metal" in table and symbol != "H":
        return table["metal"]
    raise UnknownElementError(f"element {symbol!r} has no 2D drawing radius for {kind!r} (known: {', '.join(table)})")


def data_colour(symbol: str) -> str:
    """Colour of an element as a DATA SERIES (line, scatter): its fill, or its edge colour when the fill is too light
    to read on white (H). So Au is gold, Pd blue, H ink in every per-element data plot."""
    e = get(symbol)
    r, g, b = (int(e.fill[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return e.edge if 0.2126 * r + 0.7152 * g + 0.0722 * b > DATA_COLOUR_MAX_LUMINANCE else e.fill


def check(symbols) -> None:
    """Raise UnknownElementError naming every element without an entry."""
    missing = sorted({s for s in symbols} - set(_active))
    if missing:
        raise UnknownElementError(f"elements {missing} have no entry in houseplot.elements (known: {', '.join(DEFAULTS)})")


def order(symbols) -> list:
    """Symbols in the table's order (metals first, H last), for legends."""
    return [e for e in DEFAULTS if e in set(symbols)]
