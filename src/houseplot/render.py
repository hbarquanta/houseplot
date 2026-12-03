"""Publication-quality renders of clusters, slabs (with adsorbates) and bulk cells with OVITO, ported from an
earlier project module ovito_render.py with its public names and behaviour kept. Element colours and radii come from elements.py.

    from houseplot import render as R
    img = R.render(path, **R.PRESETS["paper"])                       # PIL RGBA image, transparent background
    img = R.render(slab, **{**R.PRESETS["slab"], "centre": "adsorbate", "hh_bonds": True})
    R.reaction_panel([is_file, ts_file], ["initial state", "transition state"], "out/reaction.png")

OVITO is imported lazily, so `import houseplot` works without it.

Added to the ported renderer
  adsorbate   an explicit index list, or detected by find_adsorbate(): in a slab (periodic in x and y, metal extent below
              SLAB_MAX_FRACTION of the cell height) every H atom above the top non-H atom minus ADSORBATE_MARGIN.
              Clusters and bulk cells have none.
  replicate   "auto" (slab presets): (1, 1, 1) when an adsorbate is present (one adsorbate is drawn once), else (2, 2, 1).
  centre      "adsorbate": shift in the periodic x, y directions so the adsorbate centroid sits in the middle of the cell, with wrapping.
  wrap        True: wrap atoms into the cell (x, y only for slabs).
  hh_bonds    True: draw an H-H bond between two H closer than HH_BOND_CUTOFF.
  cut         additionally "adsorbate": remove the atoms nearer to the camera than the adsorbate (plus CUT_ADSORBATE_MARGIN), so
              side views of a slab show the adsorbate instead of the metal row in front of it (not for top views).

Environment: tested with OVITO 3.17.2 (`pip install houseplot[render]`). Do NOT set QT_QPA_PLATFORM=offscreen/minimal/vnc: those Qt plugins have no
Vulkan and OVITO fails with "Could not initialize the Vulkan graphics backend". The default works headless (Tachyon is CPU,
lavapipe provides software Vulkan); the stderr line "VkInstanceCreateInfo ... apiVersion" is harmless.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np

from . import elements

# ----------------------------------------------------------------------------------------------
# CONFIG -- every knob in one place
# ----------------------------------------------------------------------------------------------
BOND_CUTOFF = {("H", "Au"): 2.0, ("H", "Pd"): 1.9}                    # bonds=True: H-metal contacts (Angstrom); metal-metal bonds are never drawn
BOND_WIDTH, BOND_COLOR = 0.16, (0.55, 0.55, 0.55)
HH_BOND_CUTOFF = 1.2             # Angstrom, hh_bonds: above the H2 bond (0.74) and the 0.79 of the NEB transition state, below the
                                 # H-H distances of two separate adsorbed H (1.49-1.95 in the Pd(111) pair runs)
HH_H_RADIUS_SCALE = 0.6          # hh_bonds: H spheres drawn smaller so the stick between two H at ~0.8 Angstrom stays visible
ADSORBATE_MARGIN = 0.5           # Angstrom: H counts as adsorbate when above (top non-H atom - margin); rumpling of the top layer
CUT_ADSORBATE_MARGIN = 0.3       # Angstrom: cut="adsorbate" keeps atoms up to this far in front of the adsorbate's own extent
SLAB_MAX_FRACTION = 0.8          # periodic cell with metal extent above this fraction of the cell height is bulk, not a slab

DEFAULT_SIZE = (1600, 1600)      # px; (2400, 2400) for the paper
AO_BRIGHTNESS = 0.8              # ambient occlusion (the single biggest "looks pro" switch); sample counts per quality below
QUALITY = {"draft": (12, 8), "high": (32, 16)}   # quality -> (ambient-occlusion samples, antialiasing samples)
HIGH_FROM_PX = 1500              # render(quality=None) picks "high" when the larger image side is at least this; 2400 px high = ~15 s
DIRECT_LIGHT_INTENSITY = 0.9     # key light; shadows on
LEGEND_FONT, LEGEND_SIZE = 0.08, 0.3   # OVITO colour-bar legends (cn, ptm, cna): fractions of the image height
LEGEND_MARGIN = 0.22                    # extra frame width reserved on the right for the legend
PERSPECTIVE_FOV_DEG = 28.0       # perspective views: full viewing angle across the smaller image side
CELL_LINE_WIDTH = 0.1             # Angstrom; periodic cell edges (slab, bulk)
FRAME_PAD = 1.06                 # whitespace around the structure (1.0 = touching the image border)

VIEWS = {                        # name -> (azimuth_deg about z, elevation_deg above the xy plane); camera sits at -y for az=0
    "iso": (35.0, 28.0),
    "front": (0.0, 0.0),         # looks along +y, x to the right, z up
    "side": (90.0, 0.0),         # looks along +x
    "top": (0.0, 90.0),          # looks down z
    "slab": (28.0, 20.0),        # low angle for slabs: shows the layers and the adsorbates
}

COORD_CUTOFF = 3.3               # Angstrom: between the 1st (2.75-2.9) and 2nd (3.9-4.1) shell of fcc Au/Pd
CN_RANGE = (4, 12)               # colour scale for the coordination-number view
CN_BULK = 12                     # "surface" view = metal atoms with CN < CN_BULK
SURFACE_PROBE_RADIUS = 2.5       # surface_method="alpha": alpha-shape probe radius (Angstrom); result depends on it
MIX_ELEMENT = "Pd"               # color_by="mixing" / analysis tables: fraction of this element among the metal neighbours
LEGEND_TITLES = {"cn": "metal-metal CN", "mixing": "Pd fraction"}
SURFACE_DIM = 0.55              # surface view: bulk atoms are mixed this much towards grey



def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


# Named flag sets: the notebook and the skill use these, so a figure is "PRESETS[name]" plus overrides.
# replicate="auto" (slab presets): (2, 2, 1), but (1, 1, 1) when the slab carries an adsorbate.
PRESETS = {
    "paper":    dict(view="iso", color_by="element", legend=True),
    "paper_ortho_top": dict(view="top", color_by="element", legend=True),
    "cutaway":  dict(view="iso", color_by="element", cut="view", legend=True),
    "cn":       dict(view="iso", color_by="cn", legend=True),
    "surface":  dict(view="iso", color_by="surface", cut="view", legend=True),
    "ptm":      dict(view="iso", color_by="ptm", cut="view", legend=True),   # surface atoms are always "Other": cut to see the FCC/HCP interior
    "mixing":   dict(view="iso", color_by="mixing", cut="view", legend=True),    # local chemical environment: Pd fraction among metal neighbours
    "bonds":    dict(view="iso", color_by="element", bonds=True, radius_scale=0.7, legend=True),
    "no_h":     dict(view="iso", color_by="element", show_h=False, legend=True),
    "slab":     dict(view="slab", color_by="element", hide_cell=True, replicate="auto", legend=True),
    "slab_cell": dict(view="slab", color_by="element", legend=True),             # one periodic cell drawn (tall vacuum makes the slab small)
    "bulk":     dict(view="iso", color_by="element", replicate=(2, 2, 2), legend=True),        # periodic cell shown (pbc=True)
    "bulk_cut": dict(view="iso", color_by="element", replicate=(2, 2, 2), hide_cell=True, cut="view", legend=True),
    "slab_cn":  dict(view="front", color_by="cn", hide_cell=True, replicate="auto", legend=True),
}


# ----------------------------------------------------------------------------------------------
# Pipeline construction
# ----------------------------------------------------------------------------------------------
def _check_qt():
    bad = os.environ.get("QT_QPA_PLATFORM", "")
    if bad in ("offscreen", "minimal", "vnc"):
        raise RuntimeError(f"QT_QPA_PLATFORM={bad!r} breaks OVITO 3.17 rendering (no Vulkan support); unset it")


def _atoms_of(source, frame=0):
    """The ase.Atoms of a source (path: the given frame; Atoms: itself)."""
    from ase.io import read
    return source if not isinstance(source, (str, Path)) else read(str(source), index=frame)


def find_adsorbate(atoms, adsorbate=None):
    """Indices of the adsorbate: `adsorbate` if given, else (slabs only) the H atoms above the top non-H atom minus ADSORBATE_MARGIN.
    A slab is periodic in x and y with a non-H extent below SLAB_MAX_FRACTION of the cell height; clusters and bulk give []."""
    if adsorbate is not None:
        return np.asarray(sorted(adsorbate), int)
    if not (atoms.pbc[0] and atoms.pbc[1]):
        return np.zeros(0, int)
    sym = np.array(atoms.get_chemical_symbols())
    host = sym != "H"
    z = atoms.positions[:, 2]
    if not host.any() or np.ptp(z[host]) > SLAB_MAX_FRACTION * np.linalg.norm(atoms.cell[2]):
        return np.zeros(0, int)
    return np.where((sym == "H") & (z > z[host].max() - ADSORBATE_MARGIN))[0]


def _centred(atoms, ads, wrap):
    """Copy of atoms with the adsorbate centroid (minimum-image) moved to the middle of the cell in x, y, then wrapped.
    Slabs are wrapped in x, y only."""
    from ase.geometry import find_mic
    a = atoms.copy()
    slab = bool(a.pbc[0] and a.pbc[1]) and np.ptp(a.positions[:, 2]) < SLAB_MAX_FRACTION * np.linalg.norm(a.cell[2])
    if ads is not None:
        ref = a.positions[ads[0]]
        d, _ = find_mic(a.positions[ads] - ref, a.cell, a.pbc)
        centroid = ref + d.mean(axis=0)
        mid = 0.5 * (a.cell[0] + a.cell[1])
        a.translate(np.r_[(mid - centroid)[:2], 0.0])
    if wrap:
        a.wrap(pbc=[bool(a.pbc[0]), bool(a.pbc[1]), bool(a.pbc[2]) and not slab])
    return a


def make_pipeline(source, *, frame=0, color_by="element", show_h=True, bonds=False, hide_cell=None, cut=None,
                  radius_scale=1.0, view_dir=None, replicate=None, surface_method="cn", extra_modifiers=(),
                  adsorbate=None, centre=None, wrap=False, hh_bonds=False):
    """Build an OVITO pipeline (not yet in the scene). Returns (pipeline, info) where info carries
    the modifier to use for a colour-bar legend (or None).

    source        path (extxyz/xyz/POSCAR/...) or ase.Atoms
    color_by      "element" | "cn" (metal-metal coordination number) | "mixing" (fraction of MIX_ELEMENT among the
                  metal neighbours within COORD_CUTOFF: 0 = pure other-element environment, 1 = pure MIX_ELEMENT;
                  shows core/shell interfaces, segregation and alloy ordering) | "surface" (metal atoms with
                  CN < 12, bulk dimmed) | "ptm" | "cna" (structure type of the metal lattice, H ignored)
    cut           None | "view" | "adsorbate" | dict(normal=(0, 1, 0), at="com"|float): cross-section. Removes every atom on the
                  +normal side of the plane (through the metal centre unless `at` is a distance along normal).
                  "view" = the plane faces the camera: near half removed, the cut face looks at you.
    surface_method  color_by="surface" only. "cn": metal atoms with metal-metal CN < 12 (default; includes edges,
                  vertices and every under-coordinated atom). "alpha": OVITO's alpha-shape ConstructSurfaceModifier
                  (probe radius SURFACE_PROBE_RADIUS); it finds fewer atoms (116 vs 133 of 148 on the 225+36H Janus
                  cluster) and its answer depends on the probe radius. Both are definitions, not "the" surface.
    replicate     None | (nx, ny, nz) | "auto": repeat the periodic cell (after the analyses) so a slab/bulk cell looks bigger;
                  "auto" = (1, 1, 1) with an adsorbate, else (2, 2, 1)
    adsorbate     None (detect, see find_adsorbate) | list of atom indices
    centre        None | "adsorbate": put the adsorbate centroid in the middle of the cell (x, y), atoms wrapped
    wrap          True: wrap the atoms into the cell
    hh_bonds      True: draw an H-H bond where two H are closer than HH_BOND_CUTOFF
    view_dir      camera viewing direction (render() passes it; needed for cut="view")
    hide_cell     None = auto: hide for non-periodic structures (clusters), show for slabs/bulk
    show_h        False removes the H atoms before everything else (also from analyses)
    Returns info with "frame": the frame to compute (0 when the structure was prepared as a single ase.Atoms).
    """
    from ovito.io import import_file
    from ovito.modifiers import (ColorCodingModifier, CommonNeighborAnalysisModifier, RadialDistributionFunctionModifier,
                                 CreateBondsModifier, DeleteSelectedModifier, ExpressionSelectionModifier,
                                 PolyhedralTemplateMatchingModifier, SliceModifier)

    _check_qt()
    atoms = _atoms_of(source, frame)
    elements.check(atoms.get_chemical_symbols())
    ads = find_adsorbate(atoms, adsorbate)
    if replicate == "auto":
        replicate = (1, 1, 1) if len(ads) else (2, 2, 1)
    if centre not in (None, "adsorbate"):
        raise ValueError(f'centre={centre!r}: use None or "adsorbate"')
    if centre == "adsorbate" and not len(ads):
        raise ValueError('centre="adsorbate": no adsorbate found (pass adsorbate=[indices])')
    cut_adsorbate = cut == "adsorbate"
    if centre or wrap:
        atoms = _centred(atoms, ads if centre else None, wrap or bool(centre))
        source, frame = atoms, 0
    if isinstance(source, (str, Path)):
        pipe = import_file(str(source))
    else:
        from ovito.io.ase import ase_to_ovito
        from ovito.pipeline import Pipeline, StaticSource
        pipe = Pipeline(source=StaticSource(data=ase_to_ovito(source)))
    if hide_cell is None:
        hide_cell = not bool(np.any(atoms.pbc))

    def set_types(frame_, data):
        for t in data.particles_.particle_types_.types_:
            el = elements.get(t.name)
            t.color = _hex(el.fill)
            t.radius = el.radius * radius_scale * (HH_H_RADIUS_SCALE if hh_bonds and t.name == "H" else 1.0)
    pipe.modifiers.append(set_types)

    def select_where(name, want_h):
        """Selection of H (want_h=True) or of all metals (False)."""
        def f(frame_, data):
            ids = [t.id for t in data.particles.particle_types.types if t.name == name]
            mask = np.isin(np.asarray(data.particles["Particle Type"]), ids)
            data.particles_.create_property("Selection", data=(mask if want_h else ~mask).astype(np.int32))
        return f

    if not show_h:
        pipe.modifiers.append(select_where("H", True))
        pipe.modifiers.append(DeleteSelectedModifier())

    legend_mod = None
    if color_by != "element":      # analysis views edit per-particle colours, so materialise the type colours first
        from ovito.modifiers import ColorByTypeModifier
        pipe.modifiers.append(ColorByTypeModifier(operate_on="particles", property="Particle Type"))
    if color_by == "surface" and surface_method == "alpha":
        from ovito.modifiers import ConstructSurfaceModifier
        pipe.modifiers.append(select_where("H", False))
        surf_mod = ConstructSurfaceModifier(radius=SURFACE_PROBE_RADIUS, select_surface_particles=True,
                                            only_selected=True, identify_regions=False)
        surf_mod.vis.enabled = False        # do not draw the alpha-shape mesh itself
        pipe.modifiers.append(surf_mod)

        def dim_bulk_alpha(frame_, data):    # after the modifier, Selection = surface atoms (metals only)
            surf = np.asarray(data.particles["Selection"]).astype(bool)
            h_ids = [t.id for t in data.particles.particle_types.types if t.name == "H"]
            metal = ~np.isin(np.asarray(data.particles["Particle Type"]), h_ids)
            col = np.asarray(data.particles["Color"]).copy()
            bulk = metal & ~surf
            col[bulk] = col[bulk] * (1 - SURFACE_DIM) + SURFACE_DIM * 0.82
            data.particles_.create_property("Color", data=col)
        pipe.modifiers.append(dim_bulk_alpha)
    elif color_by == "cn" or color_by == "surface":
        pipe.modifiers.append(select_where("H", False))          # select the metals; H is then ignored by the analysis
        pipe.modifiers.append(RadialDistributionFunctionModifier(cutoff=COORD_CUTOFF, number_of_bins=2, only_selected=True))
        if color_by == "cn":
            legend_mod = ColorCodingModifier(property="Coordination", start_value=CN_RANGE[0], end_value=CN_RANGE[1],
                                             gradient=ColorCodingModifier.Viridis(), only_selected=True)
            pipe.modifiers.append(legend_mod)
        else:
            def dim_bulk(frame_, data):
                cn = np.asarray(data.particles["Coordination"])
                metal = np.asarray(data.particles["Selection"]).astype(bool)
                col = np.asarray(data.particles["Color"]).copy()
                bulk = metal & (cn >= CN_BULK)
                col[bulk] = col[bulk] * (1 - SURFACE_DIM) + SURFACE_DIM * 0.82
                data.particles_.create_property("Color", data=col)
            pipe.modifiers.append(dim_bulk)
    elif color_by == "mixing":
        pipe.modifiers.append(select_where("H", False))

        def neighbour_fraction(frame_, data):
            els, cnt = _neighbor_counts(data)
            k = els.index(MIX_ELEMENT) if MIX_ELEMENT in els else None
            frac = np.zeros(cnt.shape[0]) if k is None else cnt[:, k] / np.maximum(cnt.sum(axis=1), 1)
            data.particles_.create_property("Neighbour Fraction", data=frac)
        pipe.modifiers.append(neighbour_fraction)
        legend_mod = ColorCodingModifier(property="Neighbour Fraction", start_value=0.0, end_value=1.0,
                                         gradient=ColorCodingModifier.Viridis(), only_selected=True)
        pipe.modifiers.append(legend_mod)
    elif color_by in ("ptm", "cna"):
        pipe.modifiers.append(select_where("H", False))
        if color_by == "ptm":
            pipe.modifiers.append(PolyhedralTemplateMatchingModifier(rmsd_cutoff=0.15, only_selected=True))
        else:
            pipe.modifiers.append(CommonNeighborAnalysisModifier(mode=CommonNeighborAnalysisModifier.Mode.AdaptiveCutoff,
                                                                 only_selected=True))
    elif color_by != "element":
        raise ValueError(f"color_by={color_by!r}: use element|cn|mixing|surface|ptm|cna")

    if color_by != "element":      # leave nothing selected (selected atoms render red)
        from ovito.modifiers import ClearSelectionModifier
        pipe.modifiers.append(ClearSelectionModifier())

    if replicate:
        from ovito.modifiers import ReplicateModifier
        pipe.modifiers.append(ReplicateModifier(num_x=replicate[0], num_y=replicate[1], num_z=replicate[2], adjust_box=True))

    if cut:      # after the analyses, so cut-face atoms keep their real neighbours
        if cut in ("view", "adsorbate"):
            if view_dir is None:
                raise ValueError(f'cut="{cut}" needs view_dir (render() sets it)')
            normal_ = -np.asarray(view_dir, float)
            cut = dict(normal=tuple(normal_))
            if cut_adsorbate:
                if not len(ads):
                    raise ValueError('cut="adsorbate": no adsorbate found (pass adsorbate=[indices])')
                proj = atoms.positions[ads] @ (normal_ / np.linalg.norm(normal_))
                cut["at"] = float(proj.max() + CUT_ADSORBATE_MARGIN)
        normal = np.asarray(cut.get("normal", (0, 1, 0)), float)
        normal /= np.linalg.norm(normal)
        at = cut.get("at", "com")
        if at == "com":     # plane through the centre of the metal atoms (resolved on the pipeline built so far)
            d0 = pipe.compute(frame)
            t = np.asarray(d0.particles["Particle Type"])
            h_ids = [x.id for x in d0.particles.particle_types.types if x.name == "H"]
            metal = np.asarray(d0.particles.positions)[~np.isin(t, h_ids)]
            at = float(metal.mean(axis=0) @ normal)
        pipe.modifiers.append(SliceModifier(normal=tuple(normal), distance=float(at)))

    if bonds:
        mod = CreateBondsModifier(mode=CreateBondsModifier.Mode.Pairwise)
        for (a, b), r in BOND_CUTOFF.items():
            mod.set_pairwise_cutoff(a, b, r)
        mod.vis.width = BOND_WIDTH
        mod.vis.coloring_mode = type(mod.vis).ColoringMode.Uniform
        mod.vis.color = BOND_COLOR
        pipe.modifiers.append(mod)

    if hh_bonds:
        hh = CreateBondsModifier(mode=CreateBondsModifier.Mode.Pairwise)
        hh.set_pairwise_cutoff("H", "H", HH_BOND_CUTOFF)
        hh.vis.width = BOND_WIDTH
        hh.vis.coloring_mode = type(hh.vis).ColoringMode.Uniform
        hh.vis.color = BOND_COLOR
        pipe.modifiers.append(hh)

    pipe.modifiers.extend(extra_modifiers)

    def cell_style(frame_, data):
        if data.cell is not None:
            data.cell_.vis.enabled = not hide_cell
            data.cell_.vis.line_width = CELL_LINE_WIDTH
            data.cell_.vis.rendering_color = (0.25, 0.25, 0.25)
    pipe.modifiers.append(cell_style)
    return pipe, dict(legend_mod=legend_mod, color_by=color_by, hide_cell=hide_cell, frame=frame)


# ----------------------------------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------------------------------
def camera_dir(view):
    """Unit viewing direction (the way the camera looks) for a VIEWS name or an (azimuth, elevation) pair."""
    az, el = VIEWS[view] if isinstance(view, str) else view
    az, el = np.radians(az), np.radians(el)
    return (float(np.sin(az) * np.cos(el)), float(np.cos(az) * np.cos(el)), float(-np.sin(el)))


def _points(data):
    """Particle centres + radii (+ cell corners if the cell is drawn) of one frame, for camera fitting."""
    pos = np.asarray(data.particles.positions)
    radius_of = {t.id: t.radius for t in data.particles.particle_types.types}
    rad = np.array([radius_of[int(i)] for i in np.asarray(data.particles["Particle Type"])])
    pts, rads = [pos], [rad]
    if data.cell is not None and data.cell.vis.enabled:
        m = np.asarray(data.cell[:, :3]).T          # rows = cell vectors
        o = np.asarray(data.cell[:, 3])
        corners = np.array([o + a * m[0] + b * m[1] + e * m[2] for a in (0, 1) for b in (0, 1) for e in (0, 1)])
        pts.append(corners)
        rads.append(np.zeros(len(corners)))
    return np.vstack(pts), np.concatenate(rads)


def _fit_camera(vp, point_sets, d, size, pad, margin_right, perspective):
    """Fit the camera to the particles only (not the cell unless it is drawn), over one or several frames.
    Orthographic: pixels per Angstrom = min(W, H) / (2 * fov). Perspective: fov fixed, distance solved
    so every sphere centre +- radius projects inside the image. Returns px per Angstrom (ortho) or None."""
    d = np.asarray(d, float)
    d /= np.linalg.norm(d)
    up = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.99 else np.array([0.0, 1.0, 0.0])
    u = np.cross(d, up)
    u /= np.linalg.norm(u)
    v = np.cross(u, d)
    P = np.vstack([p for p, _ in point_sets])
    R = np.concatenate([r for _, r in point_sets])
    pu, pv, pd = P @ u, P @ v, P @ d
    lo_u, hi_u = (pu - R).min(), (pu + R).max()
    lo_v, hi_v = (pv - R).min(), (pv + R).max()
    hi_u += margin_right * (hi_u - lo_u)      # room for the legend on the right
    cu, cv = (lo_u + hi_u) / 2, (lo_v + hi_v) / 2
    W, H = size
    vp.camera_dir = tuple(d)
    if not perspective:
        half_u, half_v = (hi_u - lo_u) / 2 * pad, (hi_v - lo_v) / 2 * pad
        fov = max(half_u * min(W, H) / W, half_v * min(W, H) / H)
        vp.camera_pos = tuple(cu * u + cv * v + d * (pd.min() - 10.0))
        vp.fov = float(fov)
        return min(W, H) / (2 * fov)
    fov = np.radians(PERSPECTIVE_FOV_DEG)
    t = np.tan(fov / 2)
    tu, tv = t * min(W, H) / W, t * min(W, H) / H      # half-angle tangents of the horizontal / vertical extent
    # camera at c + d*s (s<0): depth of a point = pd - s. Need (|pu-cu|+R)*pad <= tu*(pd-s), same for v.
    need = np.maximum((np.abs(pu - cu) + R) * pad / tu, (np.abs(pv - cv) + R) * pad / tv) - pd
    s = -need.max()
    vp.camera_pos = tuple(cu * u + cv * v + d * s)
    vp.fov = float(fov)
    return None


def _prepare_viewport(pipe, info, *, view, size, perspective, legend, title, tripod, fit_frames):
    from ovito.vis import ColorLegendOverlay, CoordinateTripodOverlay, TextLabelOverlay, Viewport
    from ovito.qt_compat import QtCore
    d = camera_dir(view)
    up = (0, 1, 0) if abs(d[2]) > 0.99 else (0, 0, 0)
    vp = Viewport(type=Viewport.Type.Perspective if perspective else Viewport.Type.Ortho, camera_dir=d, camera_up=up)
    sets = [_points(pipe.compute(f)) for f in fit_frames]
    scale = _fit_camera(vp, sets, d, size, FRAME_PAD, LEGEND_MARGIN if legend else 0.0, perspective)
    Align = QtCore.Qt.AlignmentFlag
    if legend and info["color_by"] in ("cn", "mixing", "ptm", "cna"):
        if info["color_by"] in ("cn", "mixing"):
            ov = ColorLegendOverlay(modifier=info["legend_mod"])
            ov.title = LEGEND_TITLES[info["color_by"]]
        else:
            ov = ColorLegendOverlay(pipeline=pipe, property="particles/Structure Type")
        ov.alignment = Align.AlignRight | Align.AlignVCenter
        ov.orientation = QtCore.Qt.Orientation.Vertical
        ov.font_size = LEGEND_FONT
        ov.legend_size = LEGEND_SIZE
        ov.text_color = (0, 0, 0)
        vp.overlays.append(ov)
    if title:
        vp.overlays.append(TextLabelOverlay(text=title, alignment=Align.AlignLeft | Align.AlignTop, font_size=0.045,
                                            text_color=(0, 0, 0)))
    if tripod:
        vp.overlays.append(CoordinateTripodOverlay(alignment=Align.AlignLeft | Align.AlignBottom, size=0.09,
                                                   line_width=0.04, font_size=0.35))
    return vp, scale


def _render_frame(vp, pipe, info, frame, *, size, ao, background, legend, scale, scalebar, quality=None):
    from ovito.vis import TachyonRenderer
    ao_n, aa_n = QUALITY[quality or ("high" if max(size) >= HIGH_FROM_PX else "draft")]
    r = TachyonRenderer(ambient_occlusion=ao, ambient_occlusion_samples=ao_n,
                        ambient_occlusion_brightness=AO_BRIGHTNESS, antialiasing=True,
                        antialiasing_samples=aa_n, direct_light=True,
                        direct_light_intensity=DIRECT_LIGHT_INTENSITY, shadows=True)
    kw = dict(size=size, renderer=r, frame=frame)
    if background is None:
        kw["alpha"] = True
    else:
        kw["background"] = background
    img = _qimage_to_pil(vp.render_image(**kw))
    data = pipe.compute(frame)
    present = set(np.asarray(data.particles["Particle Type"]).tolist())
    elements_present = {t.name for t in data.particles.particle_types.types if t.id in present}
    if legend and info["color_by"] in ("element", "surface"):
        img = draw_element_legend(img, elements.order(elements_present))
    if scalebar:
        if scale is None:
            raise ValueError("scalebar needs an orthographic view (perspective=False)")
        img = draw_scalebar(img, scalebar, scale)
    return img


def render(source, out=None, *, view="iso", size=DEFAULT_SIZE, ao=True, background=None, frame=0,
           legend=True, title=None, tripod=False, perspective=False, scalebar=None, quality=None, **pipe_kwargs):
    """Render one structure (one frame of a multi-frame file) with Tachyon. Returns a PIL.Image (RGBA;
    transparent background unless `background=(r, g, b)` in 0..1) and also writes `out` (PNG) if given.
    Remaining kwargs go to make_pipeline (color_by, show_h, bonds, cut, hide_cell, replicate, radius_scale,
    surface_method, extra_modifiers, adsorbate, centre, wrap, hh_bonds). `quality` is "draft" or "high" (ambient-occlusion / antialiasing samples, see
    QUALITY; default: high from HIGH_FROM_PX pixels up). `view` is a VIEWS name or (azimuth, elevation) in degrees; `title` adds a
    text label top-left; `scalebar` = length in Angstrom (orthographic views only: exact for lengths in the
    image plane)."""
    d = camera_dir(view)
    pipe, info = make_pipeline(source, frame=frame, view_dir=d, **pipe_kwargs)
    frame = info["frame"]
    pipe.add_to_scene()
    try:
        vp, scale = _prepare_viewport(pipe, info, view=view, size=size, perspective=perspective, legend=legend,
                                      title=title, tripod=tripod, fit_frames=[frame])
        img = _render_frame(vp, pipe, info, frame, size=size, ao=ao, background=background, legend=legend,
                            scale=scale, scalebar=scalebar, quality=quality)
    finally:
        pipe.remove_from_scene()
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        img.save(out)
    return img


def render_movie(source, out, *, frames=None, every_nth=1, fps=10, png_dir=None, view="iso", size=(900, 900),
                 ao=True, legend=True, title="frame {frame}", tripod=False, perspective=False, scalebar=None,
                 quality=None, **pipe_kwargs):
    """Render the frames of a multi-frame file (MD trajectory) into a GIF at `out` (and optionally a PNG
    sequence in `png_dir`). The camera is fitted once to the union of all rendered frames, so it does not
    jump. White background (GIF has no real alpha). `title` is a format string with {frame}.
    The cross-section plane (cut=) is fixed from frame 0. Returns the list of PIL frames."""
    from ovito.vis import TextLabelOverlay
    from ovito.qt_compat import QtCore
    d = camera_dir(view)
    pipe, info = make_pipeline(source, frame=0, view_dir=d, **pipe_kwargs)
    pipe.add_to_scene()
    try:
        idx = list(frames) if frames is not None else list(range(0, pipe.num_frames, every_nth))
        fit = idx if len(idx) <= 40 else idx[:: -(-len(idx) // 40)]
        vp, scale = _prepare_viewport(pipe, info, view=view, size=size, perspective=perspective, legend=legend,
                                      title=None, tripod=tripod, fit_frames=fit)
        label = None
        if title:
            label = TextLabelOverlay(alignment=QtCore.Qt.AlignmentFlag.AlignLeft | QtCore.Qt.AlignmentFlag.AlignTop,
                                     font_size=0.045, text_color=(0, 0, 0))
            vp.overlays.append(label)
        ims = []
        for f in idx:
            if label is not None:
                label.text = title.format(frame=f)
            ims.append(_render_frame(vp, pipe, info, f, size=size, ao=ao, background=(1, 1, 1), legend=legend,
                                     scale=scale, scalebar=scalebar, quality=quality))
    finally:
        pipe.remove_from_scene()
    rgb = [im.convert("RGB") for im in ims]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    rgb[0].save(out, save_all=True, append_images=rgb[1:], duration=int(1000 / fps), loop=0)
    if png_dir:
        Path(png_dir).mkdir(parents=True, exist_ok=True)
        for f, im in zip(idx, ims):
            im.save(Path(png_dir) / f"frame_{f:06d}.png")
    return ims


def draw_scalebar(img, length_A, px_per_A, scale=1.0):
    """Black scale bar of `length_A` Angstrom, bottom-left, labelled in Angstrom (or nm from 10 A)."""
    from PIL import ImageDraw, ImageFont
    W, H = img.size
    out = img.copy()
    drw = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", int(0.035 * H * scale))
    except OSError:
        font = ImageFont.load_default()
    x0, y0 = int(0.05 * W), int(0.93 * H)
    x1 = x0 + int(round(length_A * px_per_A))
    th = max(2, int(0.006 * H))
    drw.rectangle([x0, y0 - th, x1, y0 + th], fill=(0, 0, 0, 255))
    label = f"{length_A / 10:g} nm" if length_A >= 10 else f"{length_A:g} Å"
    drw.text(((x0 + x1) // 2, y0 - th - int(0.012 * H)), label, fill=(0, 0, 0, 255), font=font, anchor="mb")
    return out


def _qimage_to_pil(qimg):
    from PIL import Image
    from ovito.qt_compat import QtGui
    q = qimg.convertToFormat(QtGui.QImage.Format.Format_RGBA8888)
    return Image.frombuffer("RGBA", (q.width(), q.height()), bytes(q.constBits()), "raw", "RGBA", q.bytesPerLine(), 1).copy()


def montage(images, ncols=None, titles=None, pad=24, bg=(255, 255, 255, 255)):
    """Tile equally sized PIL images into one sheet (white background), optional titles above each."""
    from PIL import Image, ImageDraw, ImageFont
    n = len(images)
    ncols = ncols or n
    nrows = -(-n // ncols)
    w, h = images[0].size
    title_h = 0 if titles is None else int(h * 0.08)
    sheet = Image.new("RGBA", (ncols * w + (ncols + 1) * pad, nrows * (h + title_h) + (nrows + 1) * pad), bg)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", max(12, int(h * 0.04)))
    except OSError:
        font = ImageFont.load_default()
    drw = ImageDraw.Draw(sheet)
    for k, im in enumerate(images):
        r, c = divmod(k, ncols)
        x, y = pad + c * (w + pad), pad + r * (h + title_h + pad)
        sheet.alpha_composite(im, (x, y + title_h))
        if titles:
            drw.text((x + w // 2, y + title_h // 2), titles[k], fill=(0, 0, 0, 255), font=font, anchor="mm")
    return sheet


def draw_element_legend(img, symbols=None, scale=1.0, **kw):
    """Element legend drawn with PIL: shaded discs in the element colours with labels, right edge, vertically centred.
    (OVITO's own type legend has tiny labels and cannot be restyled enough.)"""
    from PIL import Image, ImageDraw, ImageFont
    if "elements" in kw:             # old keyword name of `symbols` (ovito_render.py)
        symbols = kw.pop("elements")
    if kw or symbols is None:
        raise TypeError("draw_element_legend(img, symbols, scale=1.0)")
    W, H = img.size
    r = int(0.035 * H * scale)
    gap = int(0.03 * H * scale)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", int(0.04 * H * scale))
    except OSError:
        font = ImageFont.load_default()
    # a shaded disc, light from the upper left
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1] / r
    zz = np.sqrt(np.clip(1 - xx ** 2 - yy ** 2, 0, 1))
    light = np.clip(0.35 + 0.75 * (-0.4 * xx - 0.5 * yy + 0.77 * zz), 0, 1.15)
    inside = (xx ** 2 + yy ** 2) <= 1
    out = img.copy()
    drw = ImageDraw.Draw(out)
    x_disc = W - int(0.07 * H * scale) - r
    y0 = H // 2 - (len(symbols) * (2 * r + gap) - gap) // 2
    for k, el in enumerate(symbols):
        base = np.array(_hex(elements.get(el).fill)) * 255
        rgb = np.clip(base[None, None, :] * light[:, :, None], 0, 255).astype(np.uint8)
        a = (inside * 255).astype(np.uint8)
        disc = Image.fromarray(np.dstack([rgb, a]), "RGBA")
        cy = y0 + k * (2 * r + gap) + r
        out.alpha_composite(disc, (x_disc - r, cy - r))
        drw.ellipse([x_disc - r, cy - r, x_disc + r, cy + r], outline=(60, 60, 60, 255), width=max(1, H // 800))
        drw.text((x_disc - r - int(0.02 * H * scale), cy), el, fill=(0, 0, 0, 255), font=font, anchor="rm")
    return out


# ----------------------------------------------------------------------------------------------
# Analysis tables (no rendering): the same neighbour logic as the colour views, as numbers
# ----------------------------------------------------------------------------------------------
def _source_pipeline(source):
    from ovito.io import import_file
    if isinstance(source, (str, Path)):
        return import_file(str(source))
    from ovito.io.ase import ase_to_ovito
    from ovito.pipeline import Pipeline, StaticSource
    return Pipeline(source=StaticSource(data=ase_to_ovito(source)))


def _symbols(data):
    names = {t.id: t.name for t in data.particles.particle_types.types}     # type ids follow the file's order, never hardcode them
    return np.array([names[int(i)] for i in np.asarray(data.particles["Particle Type"])])


def _neighbor_counts(data, cutoff=COORD_CUTOFF):
    """(elements, counts): counts[i, k] = number of metal neighbours of element elements[k] within `cutoff` of particle i.
    H is never counted as a neighbour; periodic cells are respected. (The row of an H particle is meaningless.)"""
    from ovito.data import CutoffNeighborFinder
    sym = _symbols(data)
    els = sorted(set(sym) - {"H"})
    col = {e: k for k, e in enumerate(els)}
    cnt = np.zeros((len(sym), len(els)), int)
    finder = CutoffNeighborFinder(cutoff, data)
    for i in range(len(sym)):
        for nb in finder.find(i):
            s_ = sym[nb.index]
            if s_ != "H":
                cnt[i, col[s_]] += 1
    return els, cnt


def atom_table(source, frame=0, cutoff=COORD_CUTOFF):
    """Per-atom DataFrame of one frame: element, x, y, z, r_com (distance to the metal centre of mass; only meaningful for
    clusters), cn (metal-metal CN), n_<El> (metal neighbours per element), frac_<MIX_ELEMENT> (fraction of those that are
    MIX_ELEMENT) and surface (cn < CN_BULK). H rows have NaN in the metal columns."""
    import pandas as pd
    data = _source_pipeline(source).compute(frame)
    sym = _symbols(data)
    pos = np.asarray(data.particles.positions)
    metal = sym != "H"
    els, cnt = _neighbor_counts(data, cutoff)
    cn = cnt.sum(axis=1).astype(float)
    df = pd.DataFrame({"element": sym, "x": pos[:, 0], "y": pos[:, 1], "z": pos[:, 2]})
    df["r_com"] = np.linalg.norm(pos - pos[metal].mean(axis=0), axis=1)
    df["cn"] = cn
    for k, e in enumerate(els):
        df[f"n_{e}"] = cnt[:, k].astype(float)
    if MIX_ELEMENT in els:
        df[f"frac_{MIX_ELEMENT}"] = cnt[:, els.index(MIX_ELEMENT)] / np.maximum(cn, 1)
    df.loc[~metal, [c for c in df.columns if c not in ("element", "x", "y", "z", "r_com")]] = np.nan
    df["surface"] = pd.Series(cn < CN_BULK, dtype="boolean").mask(~metal)
    return df


def radial_profile(table, dr=1.5, rmax=None):
    """Radial composition profile of a cluster from `atom_table`: shells of width `dr` (Angstrom) around the metal centre of
    mass. Columns: r_mid, n_atoms, one x_<El> per element (fraction of the shell's atoms), mean_cn. Thermal noise and the
    small atom counts per shell make single-frame profiles of 55-225 atom clusters noisy: say which frame(s)."""
    import pandas as pd
    m = table[table.element != "H"]
    rmax = rmax or float(m.r_com.max()) + dr
    edges = np.arange(0.0, rmax + dr, dr)
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sh = m[(m.r_com >= lo) & (m.r_com < hi)]
        if len(sh) == 0:
            continue
        row = {"r_mid": 0.5 * (lo + hi), "n_atoms": len(sh)}
        for e in sorted(m.element.unique()):
            row[f"x_{e}"] = float((sh.element == e).mean())
        row["mean_cn"] = float(sh.cn.mean())
        rows.append(row)
    return pd.DataFrame(rows)


def site_exchange(source, frames=None, every_nth=1, reference_frame=0):
    """Atoms sitting on a lattice site of a *different* metal than at `reference_frame`, along a trajectory (Wigner-Seitz
    analysis, per-type occupancies; every atom is assigned to its nearest reference site). Returns a DataFrame: frame,
    foreign (number of metal atoms on a site whose reference atom is another metal), fraction (of metal atoms),
    vacancies (WignerSeitz.vacancy_count: sites with no atom of any type). H atoms are ignored in `foreign`.
    Caveat: for hot clusters atoms drift between sites without exchanging, so `vacancies` is large (it was 97 of 459 at
    frame 100 of a 900 K trajectory); `foreign` is the segregation/mixing observable, `vacancies` is not."""
    import pandas as pd
    from ovito.modifiers import WignerSeitzAnalysisModifier
    pipe = _source_pipeline(source)
    ws = WignerSeitzAnalysisModifier(per_type_occupancies=True)
    ws.reference_frame = reference_frame
    pipe.modifiers.append(ws)
    idx = list(frames) if frames is not None else list(range(0, pipe.num_frames, every_nth))
    rows = []
    for f in idx:
        d = pipe.compute(f)
        names = {t.id: t.name for t in d.particles.particle_types.types}
        ids = sorted(names)                                    # Occupancy columns follow the sorted type ids
        occ = np.asarray(d.particles["Occupancy"])
        site = np.array([ids.index(int(t)) for t in np.asarray(d.particles["Particle Type"])])
        metal_cols = [k for k, i in enumerate(ids) if names[i] != "H"]
        site_is_metal = np.isin(site, metal_cols)
        own = occ[np.arange(len(site)), site]
        foreign = int((occ[:, metal_cols].sum(axis=1) - own)[site_is_metal].sum())
        n_metal = int(occ[:, metal_cols].sum())
        rows.append({"frame": f, "foreign": foreign, "fraction": foreign / max(n_metal, 1),
                     "vacancies": int(d.attributes["WignerSeitz.vacancy_count"])})
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------
# Reaction panel: structures in columns, views in rows, through figure.save with a caption
# ----------------------------------------------------------------------------------------------
PANEL_SIZE = (1000, 1000)        # px of one OVITO render before cropping
PANEL_QUALITY = "high"
PANEL_WIDTH_IN = 2.5             # inches per column
PANEL_CROP_PAD = 0.04            # fraction of the larger crop side kept as margin around the structures
PANEL_PRESET = {**PRESETS["slab"], "replicate": (1, 1, 1), "centre": "adsorbate", "wrap": True, "hh_bonds": True, "legend": False}
PANEL_CUT = {"top": None}        # per view: cut for the other views is "adsorbate" (the metal row in front would hide the H)


def _crop_box(images, pad):
    """One crop box (left, upper, right, lower) containing the non-transparent pixels of all images."""
    boxes = [im.getchannel("A").getbbox() for im in images]
    l, u = min(b[0] for b in boxes), min(b[1] for b in boxes)
    r, d = max(b[2] for b in boxes), max(b[3] for b in boxes)
    m = int(pad * max(r - l, d - u))
    W, H = images[0].size
    return max(l - m, 0), max(u - m, 0), min(r + m, W), min(d + m, H)


def reaction_panel(structures, labels, out, views=("top", "side"), caption=None, **render_kwargs):
    """One row per view, one column per structure, panel-lettered, saved with figure.save to `out` (png, pdf, caption.md).
    structures are paths or ase.Atoms, rendered with PANEL_PRESET (one cell, adsorbate centred, H-H bond where d < HH_BOND_CUTOFF).
    Images of one row share one crop. `caption` defaults to a description of what is drawn; pass your own for the figure's message.
    Returns the matplotlib figure."""
    import matplotlib.pyplot as plt
    from .figure import figure, panel_labels, save
    from .style import set_style
    if len(structures) != len(labels):
        raise ValueError("structures and labels must have the same length")
    set_style()
    rows = []
    for view in views:
        rows.append([render(s, size=PANEL_SIZE, quality=PANEL_QUALITY, **{**PANEL_PRESET, "cut": PANEL_CUT.get(view, "adsorbate"), **render_kwargs, "view": view}) for s in structures])
    boxes = [_crop_box(r, PANEL_CROP_PAD) for r in rows]
    ratios = [(b[3] - b[1]) / (b[2] - b[0]) for b in boxes]
    fig, axes = figure("single", figsize=(PANEL_WIDTH_IN * len(structures), PANEL_WIDTH_IN * sum(ratios)),
                         nrows=len(views), ncols=len(structures), squeeze=False, gridspec_kw={"height_ratios": ratios})
    for i, (view, imgs, box) in enumerate(zip(views, rows, boxes)):
        for j, img in enumerate(imgs):
            ax = axes[i, j]
            ax.imshow(img.crop(box))
            ax.axis("off")
            if i == 0:
                ax.set_title(labels[j], loc="center", pad=28)
        axes[i, 0].text(-0.03, 0.5, f"{view} view", transform=axes[i, 0].transAxes, rotation=90, ha="right", va="center")
    panel_labels(axes)
    syms = set()
    for s in structures:
        syms |= set(_atoms_of(s).get_chemical_symbols())
    handles = [plt.Line2D([], [], marker="o", ls="", markersize=10, markerfacecolor=elements.get(e).fill,
                          markeredgecolor=elements.get(e).edge, label=e) for e in elements.order(syms)]
    fig.legend(handles=handles, loc="center left", bbox_to_anchor=(1.0, 0.5), edgecolor=elements.get("H").edge,
               framealpha=1.0, fancybox=False)
    names = ", ".join(f"{l}: {Path(s).name if isinstance(s, (str, Path)) else 'ase.Atoms'}" for l, s in zip(labels, structures))
    caption = caption or (f"{' and '.join(views).capitalize()} view of {', '.join(labels)} ({names}). One periodic cell, adsorbate "
                          f"centred, atoms wrapped into the cell; H-H bond drawn where d(H-H) < {HH_BOND_CUTOFF} A (H drawn smaller). "
                          f"OVITO/Tachyon render, element colours and radii from houseplot.elements.")
    out = Path(out)
    save(fig, out.stem, out.parent, caption=caption)
    return fig
