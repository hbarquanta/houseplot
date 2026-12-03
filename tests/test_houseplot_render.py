"""houseplot.render: one small OVITO render, and the adsorbate logic without OVITO."""
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
import numpy as np  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(LIB))
from houseplot import render as R  # noqa: E402

ase = pytest.importorskip("ase")
from ase.build import add_adsorbate, fcc111  # noqa: E402


def _slab():
    s = fcc111("Pd", (2, 2, 3), vacuum=10.0, periodic=True)
    add_adsorbate(s, "H", 1.0, "fcc")
    add_adsorbate(s, "H", 1.0, "hcp")
    return s


def test_adsorbate_detection():
    s = _slab()
    assert list(R.find_adsorbate(s)) == [len(s) - 2, len(s) - 1]
    assert list(R.find_adsorbate(s, adsorbate=[0])) == [0]
    cluster = s.copy()
    cluster.pbc = False
    assert len(R.find_adsorbate(cluster)) == 0


def test_centre_puts_adsorbate_in_middle():
    s = _slab()
    c = R._centred(s, R.find_adsorbate(s), True)
    ads = c.positions[R.find_adsorbate(s), :2].mean(axis=0)
    mid = 0.5 * (c.cell[0] + c.cell[1])[:2]
    assert np.allclose(ads, mid, atol=1.0)       # two H at different sites: the centroid, up to wrapping of one H


def test_render_png(tmp_path):
    pytest.importorskip("ovito")
    out = tmp_path / "r.png"
    img = R.render(_slab(), out=out, size=(320, 240), **{**R.PRESETS["slab"], "view": "top", "centre": "adsorbate", "hh_bonds": True})
    assert out.stat().st_size > 1000 and img.size == (320, 240)
    from PIL import Image
    with Image.open(out) as im:
        assert im.size == (320, 240) and im.getchannel("A").getbbox() is not None


def test_unknown_element_in_render_names_it():
    pytest.importorskip("ovito")
    from ase import Atoms
    with pytest.raises(LookupError, match="Zr"):
        R.render(Atoms("Zr", positions=[[0, 0, 0]]), size=(100, 100))
