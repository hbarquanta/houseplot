"""Pd colour candidates side by side: the same Au-Pd-H cluster and slab rendered with OVITO (houseplot.render), once
with the library Pd (elements.DEFAULTS, #3f7fbf) and once with the old grey-blue Pd (legacy.PD_GREY_OLD, #8da0b5).
#3f7fbf was chosen from this figure (2026-12-03).

    <python with OVITO and houseplot> examples/pd_colour_comparison.py   # writes examples/pd_colour_comparison.{png,pdf,caption.md}

Structures are built here with ASE (seeded, so every run gives the same picture); they are test pieces, not results.
"""
from pathlib import Path

import numpy as np
from ase.build import add_adsorbate, fcc111
from ase.cluster import Icosahedron

import houseplot as hp
from houseplot import elements, legacy
from houseplot import render as R

HERE = Path(__file__).resolve().parent

# CONFIG ---------------------------------------------------------------------------------------------------------------
SEED = 7
CLUSTER_SHELLS = 4                 # icosahedron with 4 shells: 147 atoms
PD_FRACTION = 0.5                  # random Au/Pd occupation of the cluster sites
N_H_CLUSTER = 10                   # H atoms on the cluster, each on top of a random surface atom
H_HEIGHT_A = 1.55                  # Angstrom above the metal atom, radially outward (on-top H, typical Pd-H/Au-H length)
SLAB_SIZE = (4, 4, 4)              # Pd(111) slab, layers along z
SLAB_AU_TOP = 6                    # Au atoms replacing Pd in the top layer
SLAB_H_SITES = [("fcc", (0, 0)), ("fcc", (1.5, 1.2)), ("hcp", (3.2, 0.4)), ("fcc", (2.4, 3.0))]  # (site, offset in units of a1, a2)
RENDER_SIZE = (900, 900)           # px per panel
OLD_PD = elements.Element(legacy.PD_GREY_OLD["fill"], legacy.PD_GREY_OLD["edge"], elements.DEFAULTS["Pd"].radius, 1.0)
CANDIDATES = [                     # column of the figure: (Pd entry, column title)
    (elements.DEFAULTS["Pd"], "Pd #3f7fbf (library default)"),
    (OLD_PD, "Pd #8da0b5 (old grey-blue)"),
]
ROWS = [                           # row of the figure: (structure key, render settings)
    ("cluster", dict(view="iso")),
    ("slab", dict(R.PRESETS["slab"], replicate=(1, 1, 1), wrap=True, view=(28.0, 35.0))),   # steeper than the preset: shows the surface
]
OUT_NAME = "pd_colour_comparison"
CAPTION = ("Pd colour comparison that led to the house Pd colour (#3f7fbf, chosen 2026-12-03). Left: Pd #3f7fbf "
           "(houseplot default); right: Pd #8da0b5 (the older grey-blue of earlier slab drawings, kept only in legacy.py). "
           "Top: Au-Pd icosahedral cluster (147 metal atoms, half Pd at random, 10 on-top H). Bottom: Pd(111) slab with "
           "6 Au in the top layer and 4 H in hollow sites. Au #e3b341, H #d9d8d4; OVITO 3.17.2 renders through "
           "houseplot.render, legend off. Structures are seeded test pieces built with ASE, not results.")


def build_cluster(rng):
    """Au-Pd icosahedron with on-top H atoms; positions in Angstrom."""
    atoms = Icosahedron("Au", noshells=CLUSTER_SHELLS)
    symbols = np.where(rng.random(len(atoms)) < PD_FRACTION, "Pd", "Au")
    atoms.set_chemical_symbols(list(symbols))
    centre = atoms.positions.mean(axis=0)
    radii = np.linalg.norm(atoms.positions - centre, axis=1)
    surface = np.flatnonzero(radii > radii.max() - 0.5)
    for index in rng.choice(surface, N_H_CLUSTER, replace=False):
        direction = (atoms.positions[index] - centre) / radii[index]
        atoms.append("H")
        atoms.positions[-1] = atoms.positions[index] + H_HEIGHT_A * direction
    atoms.center(vacuum=6.0)
    return atoms


def build_slab(rng):
    """Pd(111) slab with Au in the top layer and H in hollow sites."""
    slab = fcc111("Pd", size=SLAB_SIZE, vacuum=8.0)
    top = np.flatnonzero(slab.get_tags() == 1)
    for index in rng.choice(top, SLAB_AU_TOP, replace=False):
        slab[index].symbol = "Au"
    for site, (u, v) in SLAB_H_SITES:
        add_adsorbate(slab, "H", 1.0, site, offset=(u, v))
    return slab


def main():
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    rng = np.random.default_rng(SEED)
    structures = {"cluster": build_cluster(rng), "slab": build_slab(rng)}
    hp.set_style()
    fig, axes = hp.figure("single", figsize=(8.0, 8.4), nrows=len(ROWS), ncols=len(CANDIDATES))
    for col, (pd_entry, title) in enumerate(CANDIDATES):
        elements.VARIANTS["comparison"] = {"Pd": pd_entry}     # this column's Pd, selected by name as any variant
        elements.use("comparison")
        for row, (key, settings) in enumerate(ROWS):
            img = R.render(structures[key], size=RENDER_SIZE, **{**settings, "legend": False})
            ax = axes[row, col]
            ax.imshow(img)
            ax.set_axis_off()
            if row == 0:
                ax.set_title(title, loc="center", fontsize=11)
    elements.use()
    del elements.VARIANTS["comparison"]
    swatches = [("Au", elements.DEFAULTS["Au"]), ("Pd #3f7fbf", elements.DEFAULTS["Pd"]),
                ("Pd #8da0b5", OLD_PD), ("H", elements.DEFAULTS["H"])]
    handles = [Line2D([], [], marker="o", ls="", markersize=12, markerfacecolor=e.fill, markeredgecolor=e.edge, label=name)
               for name, e in swatches]
    fig.legend(handles=handles, loc="lower center", ncol=len(handles), bbox_to_anchor=(0.5, 0.0), edgecolor=hp.palette.INK,
               fancybox=False, framealpha=1.0)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.07, wspace=0.02, hspace=0.02)
    png = hp.save(fig, OUT_NAME, HERE, caption=CAPTION)
    plt.close(fig)
    print(png)


if __name__ == "__main__":
    main()
