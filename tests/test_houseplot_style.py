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


def test_rc_params_are_what_set_style_applies():
    hp.set_style("notebook", outlined_patches=True)
    rc = hp.rc_params("notebook", outlined_patches=True)
    validated = mpl.RcParams(rc)            # same value types as rcParams (e.g. font.family as a list)
    assert all(mpl.rcParams[k] == validated[k] for k in rc)
    assert rc["axes.linewidth"] == 1.3 and rc["patch.force_edgecolor"] is True


def test_legend_on_a_figure():
    fig, ax = mpl.pyplot.subplots()
    ax.plot([0, 1], label="a")
    assert hp.legend(fig, loc="lower center") is not None
    mpl.pyplot.close(fig)


def test_legend_with_explicit_handles_on_an_unlabelled_axes():
    fig, ax = mpl.pyplot.subplots()
    (line,) = ax.plot([0, 1])
    assert hp.legend(ax, handles=[line], labels=["a"]) is not None
    assert hp.legend(ax) is None or ax.get_legend_handles_labels()[0] == []
    mpl.pyplot.close(fig)
