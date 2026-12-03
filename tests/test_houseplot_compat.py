"""houseplot.compat provides every public name of the three old style files."""
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
LIB = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(LIB))
from houseplot import compat  # noqa: E402

# Public names of the three old style files as they were on 2026-11-14, before they became wrappers around
# houseplot.compat (read then with ast from the files; frozen here because the files no longer define them).
OLD_NAMES = {
    "style module with COLORS and apply_house_style": ['COLORS', 'apply_house_style', 'finish', 'mpl', 'plt'],
    "style module with palette, roles and set_paper_style": ['AQUA', 'ATOM_RADII', 'BLUE', 'COLORS', 'DARK_BLUE', 'DARK_ORANGE', 'ELEMENT_COLORS', 'INK', 'INK2', 'LIGHT', 'LIGHT_BLUE', 'LIGHT_ORANGE', 'LIGHT_VIOLET', 'MID_BLUE', 'MODEL_COLORS', 'MUTED', 'ORANGE', 'PAPER_COLORS', 'PAPER_RC', 'VIOLET', 'apply_house_style', 'finish', 'mpl', 'plt', 'save', 'set_paper_style', 'set_style'],
    "style module with the model-family shades": ['AQUA', 'BLUE', 'DARK_BLUE', 'DARK_ORANGE', 'INK', 'INK2', 'LIGHT', 'LIGHT_BLUE', 'LIGHT_ORANGE', 'LIGHT_VIOLET', 'MID_BLUE', 'MUTED', 'ORANGE', 'Path', 'VIOLET', 'apply_house_style', 'cycler', 'mpl', 'save', 'set_style'],
}


@pytest.mark.parametrize("name", list(OLD_NAMES))
def test_compat_exports_old_names(name):
    assert set(OLD_NAMES[name]) - set(compat.__all__) == set()
    assert all(hasattr(compat, n) for n in compat.__all__)


def test_old_values_kept():
    assert compat.COLORS["hse06"] == "#2f6fb5" and compat.COLORS["pbe"] == "#e08a2e"
    assert compat.ELEMENT_COLORS == {"Au": "#e3b341", "Pd": "#3f7fbf", "H": "#f4f4f4"}
    assert compat.ATOM_RADII == {"Au": 1.4, "Pd": 1.35, "H": 0.45}
    assert compat.MODEL_COLORS["round 2"] == compat.BLUE
