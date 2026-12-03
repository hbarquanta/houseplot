"""houseplot: palette.py exposes exactly the values of palette.toml, unchanged since the palette became a data file."""
import sys
import tomllib
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))
from houseplot import palette  # noqa: E402

DATA = tomllib.loads((SRC / "houseplot" / "palette.toml").read_text())

# Values of palette.py on 2026-12-02 (before the palette became a data file).
BEFORE_MOVE = {
    "BLUE": "#2a78d6", "ORANGE": "#eb6834", "AQUA": "#1baf7a", "VIOLET": "#6250d6",
    "INK": "#0b0b0b", "INK2": "#52514e", "MUTED": "#8a8984", "LIGHT": "#e6e5e1", "GRID": "#e6e5e1", "SURFACE": "#ffffff",
    "LIGHT_BLUE": "#a9c8f0", "LIGHT_ORANGE": "#f2a27f", "LIGHT_VIOLET": "#c7c0f0",
    "MID_BLUE": "#6fa3e6", "DARK_BLUE": "#1d4f94", "DARK_ORANGE": "#b5421a",
    "NEUTRAL": "#898781", "WARN": "#c0392b", "NOT_CONVERGED_FILL": "#f3d2c4",
    "SPIN_DOWN": "#2a7ad6", "BOND_GREEN": "#2a9d3a", "SOFT_INK": "#222222", "FIXED_RING": "#111111",
    "SITE_GREY": "#cfcfcf", "SITE_GREY_EDGE": "#777777",
}


def test_palette_dict_equals_data_file():
    assert palette.PALETTE == DATA["colors"]


@pytest.mark.parametrize("name", list(DATA["colors"]))
def test_module_name_equals_data_file(name):
    assert getattr(palette, name) == DATA["colors"][name]


def test_values_unchanged_by_move():
    assert palette.PALETTE == BEFORE_MOVE
    assert list(palette.PALETTE) == list(BEFORE_MOVE)


def test_cycle_from_data_file():
    assert palette.CYCLE == ("ORANGE", "BLUE", "AQUA", "VIOLET", "MUTED", "INK")


def test_mix_with_white():
    # 0.5 of pure black on white is mid grey 127.5 -> 128 (round half to even gives 128)
    assert palette.mix_with_white("#000000", 0.5) == "#808080"
    assert palette.mix_with_white("#2a78d6", 1.0) == "#2a78d6"
    assert palette.mix_with_white("#2a78d6", 0.0) == "#ffffff"
    with pytest.raises(ValueError):
        palette.mix_with_white("#2a78d6", 1.5)
