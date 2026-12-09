"""houseplot.pca: explained-variance bars with a cumulative line, and the PC1-PC2 cluster map.

Written from the specification only (without reading the implementation). Inputs are tiny and every expected value is
known by construction.
"""
import sys
from pathlib import Path

import pytest

pytest.importorskip("matplotlib")
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402

LIB = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(LIB))
from houseplot import palette  # noqa: E402

RATIOS = [0.5, 0.25, 0.125, 0.0625]
FEATURES = np.array([[0.0, 0.0], [0.1, 0.0], [5.0, 5.0], [5.1, 5.0], [10.0, 0.0]])
LABELS = np.array([0, 0, 1, 1, 2])


@pytest.fixture
def ax():
    figure, axes = plt.subplots()
    yield axes
    plt.close(figure)


def point_colours(axes):
    """{(x, y): rgba tuple} of every scattered point of the axes, over all collections."""
    found = {}
    for collection in axes.collections:
        offsets = np.asarray(collection.get_offsets())
        faces = np.broadcast_to(np.asarray(collection.get_facecolor()), (len(offsets), 4))
        for point, face in zip(offsets, faces):
            found[tuple(float(v) for v in point)] = tuple(float(v) for v in face)
    return found


def collection_with_offsets(axes, expected):
    expected = np.asarray(expected, dtype=float)
    for collection in axes.collections:
        offsets = np.asarray(collection.get_offsets(), dtype=float)
        if offsets.shape == expected.shape and np.allclose(offsets, expected):
            return collection
    return None


# ------------------------------------------------------------------ explained_variance

def test_explained_variance_draws_one_bar_per_component_and_the_cumulative_line(ax):
    """Bars at x = 1..m with the ratios as heights; the line carries np.cumsum(ratios) at the same x."""
    from houseplot import pca
    assert pca.explained_variance(ax, RATIOS) is ax
    bars = ax.patches
    assert [round(b.get_x() + b.get_width() / 2) for b in bars] == [1, 2, 3, 4]
    assert np.allclose([b.get_height() for b in bars], RATIOS)
    line = ax.lines[0]
    assert np.allclose(line.get_xdata(), [1, 2, 3, 4]) and np.allclose(line.get_ydata(), np.cumsum(RATIOS))


def test_explained_variance_axis_labels_name_variance_and_component(ax):
    from houseplot import pca
    pca.explained_variance(ax, RATIOS)
    assert "variance" in ax.get_ylabel().lower() and "component" in ax.get_xlabel().lower()


@pytest.mark.parametrize("bad", [[[0.5, 0.2]], [0.5, float("nan")], [0.5, -0.1], [1.2], [0.7, 0.7]])
def test_explained_variance_refuses_bad_ratios(ax, bad):
    """Not 1-D, not finite, outside [0, 1], or a sum above 1 raise ValueError."""
    from houseplot import pca
    with pytest.raises(ValueError):
        pca.explained_variance(ax, bad)


# ------------------------------------------------------------------ cluster_map

def test_cluster_map_draws_every_point_and_returns_the_axes(ax):
    """Without picks and centres the offsets of all collections add up to the 5 points."""
    from houseplot import pca
    assert pca.cluster_map(ax, FEATURES, LABELS) is ax
    assert sum(len(c.get_offsets()) for c in ax.collections) == len(FEATURES)
    assert set(point_colours(ax)) == {tuple(p) for p in FEATURES[:, :2].tolist()}


def test_cluster_map_colours_clusters_differently_and_members_alike(ax):
    """Labels 0, 0, 1, 1, 2: members of one cluster share a colour, consecutive clusters differ."""
    from houseplot import pca
    pca.cluster_map(ax, FEATURES, LABELS)
    colour = point_colours(ax)
    p = [tuple(row) for row in FEATURES[:, :2].tolist()]
    assert colour[p[0]] == colour[p[1]] and colour[p[2]] == colour[p[3]]
    assert colour[p[0]] != colour[p[2]] and colour[p[2]] != colour[p[4]]


def test_cluster_map_colours_come_from_the_palette_or_its_lightened_versions(ax):
    """Every point colour equals a palette colour or a mix_with_white of one (fractions tried in steps of 0.01)."""
    from houseplot import pca
    pca.cluster_map(ax, FEATURES, LABELS)
    allowed = []
    for name in list(palette.CYCLE) + ["INK"]:
        base = palette.get(name)
        for fraction in np.linspace(0.0, 1.0, 101):
            allowed.append(to_rgba(palette.mix_with_white(base, float(fraction))))
    allowed = np.array(allowed)
    for face in point_colours(ax).values():
        assert np.min(np.abs(allowed[:, :3] - np.array(face[:3])).max(axis=1)) < 1.5 / 255


def test_cluster_map_draws_the_picks_on_top_with_an_ink_edge(ax):
    """A collection with exactly the offsets of features[picks, :2] exists, is drawn last and has the edge colour INK."""
    from houseplot import pca
    picks = [1, 4]
    pca.cluster_map(ax, FEATURES, LABELS, picks=picks)
    layer = collection_with_offsets(ax, FEATURES[picks, :2])
    assert layer is not None and ax.collections[-1] is layer
    assert np.allclose(np.asarray(layer.get_edgecolor())[:, :3], to_rgba(palette.INK)[:3])


def test_cluster_map_draws_the_centres(ax):
    """A collection with exactly the offsets centres[:, :2] exists."""
    from houseplot import pca
    centres = np.array([[0.05, 0.0], [5.05, 5.0], [10.0, 0.0]])
    pca.cluster_map(ax, FEATURES, LABELS, centres=centres)
    assert collection_with_offsets(ax, centres[:, :2]) is not None


def test_cluster_map_axis_labels_with_explained_variance(ax):
    from houseplot import pca
    pca.cluster_map(ax, FEATURES, LABELS, explained=[0.4, 0.3])
    assert ax.get_xlabel() == "PC1 (40.0 % of variance)" and ax.get_ylabel() == "PC2 (30.0 % of variance)"


def test_cluster_map_axis_labels_without_explained_variance(ax):
    from houseplot import pca
    pca.cluster_map(ax, FEATURES, LABELS)
    assert ax.get_xlabel() == "PC1" and ax.get_ylabel() == "PC2"


def test_cluster_map_uses_only_the_first_two_columns(ax):
    """Three-column features: the third column is not plotted (offsets equal the first two columns)."""
    from houseplot import pca
    wide = np.hstack([FEATURES, np.arange(5.0).reshape(5, 1) + 100])
    pca.cluster_map(ax, wide, LABELS)
    assert set(point_colours(ax)) == {tuple(p) for p in FEATURES.tolist()}


@pytest.mark.parametrize("features, labels, picks", [
    (np.zeros((5, 1)), LABELS, None),             # fewer than two columns
    (FEATURES, LABELS[:3], None),                 # labels of the wrong length
    (FEATURES, LABELS, [0, 5]),                   # a pick index out of range
])
def test_cluster_map_refuses_bad_input(ax, features, labels, picks):
    from houseplot import pca
    with pytest.raises(ValueError):
        pca.cluster_map(ax, features, labels, picks=picks)
