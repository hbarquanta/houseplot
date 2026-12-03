"""houseplot: save needs a caption, writes three files with provenance; compat.save warns."""
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
import matplotlib  # noqa: E402

matplotlib.use("Agg")
LIB = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(LIB))
import houseplot as hp  # noqa: E402
from houseplot import compat  # noqa: E402


def _fig():
    hp.set_style()
    fig, ax = hp.figure("single")
    ax.plot([0, 1], [0, 1], label="a")
    hp.label(ax, x="time_ps", y="energy_rmse")
    hp.finish(ax)
    return fig


@pytest.mark.parametrize("caption", [None, "", "   "])
def test_caption_mandatory(tmp_path, caption):
    with pytest.raises(ValueError):
        hp.save(_fig(), "f", tmp_path, caption=caption)
    assert list(tmp_path.iterdir()) == []


def test_three_files_and_provenance(tmp_path):
    hp.save(_fig(), "f", tmp_path, caption="A line.")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["f.caption.md", "f.pdf", "f.png"]
    assert (tmp_path / "f.caption.md").read_text().strip() == "A line."
    for ext in ("png", "pdf"):
        prov = hp.provenance(tmp_path / f"f.{ext}")
        assert prov["StyleVersion"] == hp.STYLE_VERSION
        assert prov["GitCommit"]


def test_compat_save_warns_once_and_saves(tmp_path):
    compat._warned = False
    with pytest.warns(UserWarning, match="caption"):
        compat.save(_fig(), "old", tmp_path)
    assert (tmp_path / "old.png").exists()
    compat.save(_fig(), "old2", tmp_path)          # second call: no new warning
    assert (tmp_path / "old2.caption.md").read_text().startswith("NO CAPTION")


def test_unknown_figure_kind():
    with pytest.raises(ValueError):
        hp.figure("poster")
