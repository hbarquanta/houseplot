"""houseplot: the element table."""
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
LIB = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(LIB))
from houseplot import elements  # noqa: E402

TEST_STRUCTURES = {"cluster": ["Au", "Pd", "H"], "pd_slab": ["Pd", "H"], "cu2o_slab": ["Cu", "O", "H"]}


@pytest.fixture(autouse=True)
def _reset():
    elements.use()
    yield
    elements.use()


@pytest.mark.parametrize("name", TEST_STRUCTURES)
def test_structure_elements_resolve(name):
    elements.check(TEST_STRUCTURES[name])
    for s in TEST_STRUCTURES[name]:
        e = elements.get(s)
        assert e.radius > 0 and e.fill.startswith("#") and e.edge.startswith("#")


def test_unknown_element_raises_naming_it():
    with pytest.raises(elements.UnknownElementError, match="Zr"):
        elements.get("Zr")
    with pytest.raises(elements.UnknownElementError, match="Zr"):
        elements.check(["Au", "Zr"])


def test_pd_is_house_blue():
    # decided 2026-12-03: Pd #3f7fbf; the older grey-blue is no element variant any more (legacy.py only)
    assert elements.get("Pd").fill == "#3f7fbf"
    assert "pd_grey" not in elements.VARIANTS


def test_variant_selects_and_resets():
    elements.use("h_light")
    assert elements.get("H").fill == "#f4f4f4"
    assert elements.get("Au").fill == "#e3b341"
    elements.use()
    assert elements.get("H").fill == "#d9d8d4"
    with pytest.raises(KeyError):
        elements.use("nope")


def test_radii_are_ovito_defaults():
    assert {s: elements.get(s).radius for s in ("Au", "Pd", "H", "Cu", "O")} == {"Au": 1.44, "Pd": 1.37, "H": 0.46, "Cu": 1.28, "O": 0.74}


def test_order_metals_first_h_last():
    assert elements.order({"H", "Pd", "Au"}) == ["Au", "Pd", "H"]


def test_data_colour_and_dataset_roles():
    from houseplot import role
    assert elements.data_colour("Au") == elements.get("Au").fill
    assert elements.data_colour("Pd") == "#3f7fbf"
    assert elements.data_colour("H") == elements.get("H").edge      # light fill: drawn in its edge colour
    assert role("frame_source", "NS") == role("model_family", "ns_frames")


def test_pt_is_ovito_default():
    # OVITO 3.17.2 ParticleType(name="Pt").load_defaults(): colour (0.90, 0.85, 0.68), radius 1.39 (read 2026-12-17)
    assert elements.get("Pt").fill == "#e6d9ad"
    assert elements.get("Pt").radius == 1.39
