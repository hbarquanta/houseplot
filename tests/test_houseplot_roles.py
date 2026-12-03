"""houseplot: hex values live only in palette.toml, elements.py and legacy.py; roles resolve to palette names."""
import re
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
LIB = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(LIB))
import houseplot as hp  # noqa: E402
from houseplot import legacy, palette  # noqa: E402

HEX = re.compile(r"#[0-9a-fA-F]{6}\b")
ALLOWED = {"elements.py", "legacy.py"}         # palette.py reads palette.toml and holds no hex


def test_no_hex_outside_palette_elements_legacy():
    offenders = [f"{p.name}:{n}" for p in sorted((LIB / "houseplot").glob("*.py")) if p.name not in ALLOWED
                 for n, line in enumerate(p.read_text().splitlines(), 1) if HEX.search(line)]
    assert offenders == []


@pytest.mark.parametrize("group", ["model", "paper", "model_family", "functional", "frame_source", "temperature", "md_condition",
                                   "outcome", "structure", "size", "facet", "slab_size", "overlay"])
def test_roles_resolve_to_palette(group):
    from houseplot import roles
    for name, value in roles._registered[group].items():
        assert hp.role(group, name) == palette.get(value)


def test_functional_switch_and_legacy():
    assert hp.role("functional", "hse06") == palette.BLUE
    assert hp.role("functional", "pbe") == palette.ORANGE
    assert hp.role("functional", "reference") == palette.INK
    assert hp.role("functional_legacy", "hse06") == "#2f6fb5" == legacy.FUNCTIONAL_LEGACY["hse06"]
    assert hp.role("functional_legacy", "pbe") == "#e08a2e"


def test_register_roles():
    hp.register_roles("test_project", {"fit": "ORANGE"})
    assert hp.role("test_project", "fit") == palette.ORANGE
    with pytest.raises(ValueError):
        hp.register_roles("bad", {"fit": "#eb6834"})
    with pytest.raises(ValueError):
        hp.register_roles("bad", {"fit": "NOT_A_COLOUR"})
    with pytest.raises(KeyError):
        hp.role("model", "nonexistent")


def test_label_table():
    from houseplot import quantities
    assert quantities.text("h2_height") == "H$_2$ height above the top metal layer (Å)"
    assert quantities.text("energy_rel_pair") == "E − E(adsorbed pair) (eV)"
    assert quantities.text("my own label") == "my own label"
