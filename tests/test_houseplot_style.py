"""houseplot: rcParams equal the committed snapshot."""
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
import matplotlib as mpl  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(LIB))
import houseplot as hp  # noqa: E402

SNAPSHOT = LIB / "houseplot" / "rc_snapshot.json"


def _delta():
    """Keys that differ from matplotlib's defaults, JSON-ready (prop_cycle as colour list)."""
    out = {}
    for k, v in mpl.rcParams.items():
        if k in ("backend", "backend_fallback"):
            continue
        if k == "axes.prop_cycle":
            if v != mpl.rcParamsDefault[k]:
                out[k] = list(v.by_key()["color"])
        elif v != mpl.rcParamsDefault[k]:
            out[k] = list(v) if isinstance(v, tuple) else v
    return json.loads(json.dumps(out, default=str))


@pytest.fixture(autouse=True)
def _reset():
    mpl.rcdefaults()
    yield
    mpl.rcdefaults()


@pytest.mark.parametrize("variant", ["notebook", "paper"])
def test_matches_snapshot(variant):
    hp.set_style(variant)
    assert _delta() == json.loads(SNAPSHOT.read_text())[variant]


def test_unknown_variant():
    with pytest.raises(ValueError):
        hp.set_style("poster")
