"""The house palette in Python, read from palette.toml (the ONE source of hex values, shared with TikZ).

    from houseplot import palette
    palette.BLUE                   # hex string of BLUE, as in palette.toml
    palette.get("ORANGE")          # by NAME, as roles.py uses it

Hex values live only in palette.toml, elements.py (atom colours) and legacy.py (old reproductions).
"""
import tomllib
from pathlib import Path

# CONFIG ---------------------------------------------------------------------------------------------------------------
DATA_FILE = Path(__file__).resolve().parent / "palette.toml"

with DATA_FILE.open("rb") as _f:
    _DATA = tomllib.load(_f)

PALETTE = dict(_DATA["colors"])                         # NAME -> "#rrggbb", in file order
CYCLE = tuple(_DATA["cycle"]["order"])                  # house colour cycle (palette NAMES)
FILL_FRACTION = float(_DATA["tikz"]["fill_fraction"])   # share of the colour in a light schematic fill (0-1)

# Module-level names, one per colour, so `from houseplot.palette import BLUE` keeps working.
BLUE, ORANGE, AQUA, VIOLET = PALETTE["BLUE"], PALETTE["ORANGE"], PALETTE["AQUA"], PALETTE["VIOLET"]
INK, INK2, MUTED, LIGHT = PALETTE["INK"], PALETTE["INK2"], PALETTE["MUTED"], PALETTE["LIGHT"]
GRID, SURFACE = PALETTE["GRID"], PALETTE["SURFACE"]
LIGHT_BLUE, LIGHT_ORANGE, LIGHT_VIOLET = PALETTE["LIGHT_BLUE"], PALETTE["LIGHT_ORANGE"], PALETTE["LIGHT_VIOLET"]
MID_BLUE, DARK_BLUE, DARK_ORANGE = PALETTE["MID_BLUE"], PALETTE["DARK_BLUE"], PALETTE["DARK_ORANGE"]
NEUTRAL, WARN = PALETTE["NEUTRAL"], PALETTE["WARN"]
NOT_CONVERGED_FILL = PALETTE["NOT_CONVERGED_FILL"]
SPIN_DOWN, BOND_GREEN = PALETTE["SPIN_DOWN"], PALETTE["BOND_GREEN"]
SOFT_INK, FIXED_RING = PALETTE["SOFT_INK"], PALETTE["FIXED_RING"]
SITE_GREY, SITE_GREY_EDGE = PALETTE["SITE_GREY"], PALETTE["SITE_GREY_EDGE"]


def get(name: str) -> str:
    """Hex of a palette colour by NAME."""
    try:
        return PALETTE[name]
    except KeyError:
        raise KeyError(f"{name!r} is not a palette colour; known: {', '.join(PALETTE)}") from None


def mix_with_white(hex_colour: str, fraction: float) -> str:
    """Hex of `fraction` (0-1) of `hex_colour` mixed with white (1 - fraction), rounded per channel.
    fraction 1 returns the colour, 0 returns white. Same rule as xcolor's `colour!percent!white`."""
    if not 0.0 <= fraction <= 1.0:
        raise ValueError(f"fraction {fraction} outside 0-1")
    channels = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    mixed = (round(fraction * c + (1.0 - fraction) * 255) for c in channels)
    return "#" + "".join(f"{c:02x}" for c in mixed)
