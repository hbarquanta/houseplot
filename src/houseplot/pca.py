"""Figures of a principal component analysis (PCA) in the house style.

    from houseplot import pca
    pca.explained_variance(ax, ratios)                                  # share per component and cumulative
    pca.cluster_map(ax, features, labels, picks=picks, explained=ratios)  # PC1 against PC2, picks on top

Colours come from the palette by NAME; no hex value here. Style of the PCA scatter plots of the group: every point has a
thin black edge, is semi-transparent and rasterized; the legend sits inside the axes (loc="best").
"""
import numpy as np

from . import palette as P

# CONFIG ---------------------------------------------------------------------------------------------------------------
BAR_COLOUR = "BLUE"              # share of the variance of one component
CUMULATIVE_COLOUR = "ORANGE"     # cumulative share
POOL_COLOUR = "LIGHT_BLUE"       # all frames when there are more clusters than colours (clusters are not told apart by colour)
UNCLUSTERED_COLOUR = "LIGHT"     # frames without a cluster (label -1), e.g. left out by a rule
CLUSTER_COLOURS = ("BLUE", "AQUA", "VIOLET")   # house cycle without the pick colour: one colour per cluster, at most this many
POINT = {"s": 28, "alpha": 0.6, "edge": "INK", "linewidth": 0.6}   # pool points (s in points^2)
PICK = {"marker": "o", "s": 80, "colour": "ORANGE", "edge": "INK", "linewidth": 0.9}
CENTRE = {"marker": "X", "s": 70, "colour": "INK"}
LEGEND = {"loc": "best", "framealpha": 1.0, "fancybox": False}
# ----------------------------------------------------------------------------------------------------------------------


def _ratios(ratios) -> np.ndarray:
    values = np.asarray(ratios, dtype=np.float64)
    if values.ndim != 1 or values.size == 0:
        raise ValueError(f"ratios must be a non-empty 1-D sequence, got shape {values.shape}")
    if not np.isfinite(values).all() or (values < 0).any() or (values > 1).any():
        raise ValueError("ratios must be finite shares of the variance between 0 and 1")
    if values.sum() > 1 + 1e-9:
        raise ValueError(f"the shares of the variance add up to {values.sum():.6g}, more than 1")
    return values


def explained_variance(ax, ratios, legend=True):
    """Share of the variance per principal component (bars, fraction 0-1) and the cumulative share (line), x = 1..m."""
    values = _ratios(ratios)
    component = np.arange(1, values.size + 1)
    ax.bar(component, values, color=P.get(BAR_COLOUR), edgecolor=P.INK, linewidth=0.8, label="per component", zorder=2)
    ax.plot(component, np.cumsum(values), color=P.get(CUMULATIVE_COLOUR), marker="o", markeredgecolor=P.INK,
            label="cumulative", zorder=3)
    ax.set_xticks(component)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("principal component")
    ax.set_ylabel("share of the variance")
    if legend:
        ax.legend(loc="center right", edgecolor=P.INK, framealpha=1.0, fancybox=False)
    return ax


def legend_inside(ax):
    """Legend inside the axes at the best place, opaque, black edge, square corners (house PCA style)."""
    handles, _ = ax.get_legend_handles_labels()
    if not handles:
        return None
    legend = ax.legend(edgecolor=P.INK, **LEGEND)
    legend.get_frame().set_linewidth(1.2)
    return legend


def cluster_colours(labels) -> list:
    """Point colour per frame: BLUE, AQUA, VIOLET by cluster label when there are at most that many clusters;
    more clusters: one plain colour (POOL_COLOUR) for all; label -1 (no cluster) is always light grey."""
    labels = np.asarray(labels)
    ids = sorted({int(label) for label in labels if int(label) >= 0})
    none = P.get(UNCLUSTERED_COLOUR)
    if len(ids) > len(CLUSTER_COLOURS):
        pool = P.get(POOL_COLOUR)
        return [none if int(label) < 0 else pool for label in labels]
    by_id = {cluster: P.get(CLUSTER_COLOURS[i]) for i, cluster in enumerate(ids)}
    return [none if int(label) < 0 else by_id[int(label)] for label in labels]


def cluster_map(ax, features, labels, picks=None, centres=None, explained=None, pick_label="picks",
                centre_label="cluster centres", pool_label="frames", legend=True):
    """PC1 against PC2 of all frames; picks (indices) and centres on top; legend inside the axes when `legend`.

    features (n, >=2) in PCA units; labels (n,) integer cluster ids, -1 = no cluster; picks indices into features;
    centres (k, >=2) in the same units; explained the shares of the variance of PC1 and PC2 for the axis labels.
    With at most len(CLUSTER_COLOURS) clusters the points are coloured by cluster; with more, all points have one plain
    colour and the picks (one frame per cluster) mark the clusters. Points: thin black edge, alpha, rasterized."""
    features = np.asarray(features, dtype=np.float64)
    if features.ndim != 2 or features.shape[1] < 2:
        raise ValueError("the map needs features with at least 2 columns")
    labels = np.asarray(labels)
    if labels.shape != (len(features),):
        raise ValueError(f"labels has {labels.size} entries for {len(features)} frames")
    ax.scatter(features[:, 0], features[:, 1], c=cluster_colours(labels), s=POINT["s"], alpha=POINT["alpha"],
               edgecolors=P.get(POINT["edge"]), linewidths=POINT["linewidth"], rasterized=True, zorder=2,
               label=f"{pool_label} ({len(features)})")
    if picks is not None:
        picks = np.asarray(list(picks), dtype=np.int64)
        if len(picks) and (picks.min() < 0 or picks.max() >= len(features)):
            raise ValueError(f"a pick lies outside the frames (indices 0..{len(features) - 1})")
        ax.scatter(features[picks, 0], features[picks, 1], marker=PICK["marker"], s=PICK["s"], color=P.get(PICK["colour"]),
                   edgecolors=P.get(PICK["edge"]), linewidths=PICK["linewidth"], zorder=4, label=f"{pick_label} ({len(picks)})")
    if centres is not None:
        centres = np.asarray(centres, dtype=np.float64)
        if centres.ndim != 2 or centres.shape[1] < 2:
            raise ValueError("centres need at least 2 columns")
        ax.scatter(centres[:, 0], centres[:, 1], marker=CENTRE["marker"], s=CENTRE["s"], color=P.get(CENTRE["colour"]),
                   edgecolors=P.get(PICK["edge"]), linewidths=0.5, zorder=3, label=f"{centre_label} ({len(centres)})")
    shares = [None, None] if explained is None else list(explained)[:2] + [None] * (2 - len(list(explained)[:2]))
    ax.set_xlabel("PC1" if shares[0] is None else f"PC1 ({100 * float(shares[0]):.1f} % of variance)")
    ax.set_ylabel("PC2" if shares[1] is None else f"PC2 ({100 * float(shares[1]):.1f} % of variance)")
    if legend:
        legend_inside(ax)
    return ax
