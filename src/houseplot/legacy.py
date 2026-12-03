"""Old values kept only so that old figures can be reproduced. Do not use for new figures."""

# CONFIG ---------------------------------------------------------------------------------------------------------------
# project COLORS before the house palette: the two functionals. These two hexes are NOT palette colours.
FUNCTIONAL_LEGACY = {"hse06": "#2f6fb5", "pbe": "#e08a2e"}
# ATOM_RADII of an older ase plot_atoms gallery, not the OVITO radii of elements.py
ATOM_RADII_PLOT_ATOMS = {"Au": 1.4, "Pd": 1.35, "H": 0.45}
# METAL_STYLE Pd (fill, edge): the grey-blue Pd of the older slab drawings; replaced by elements.DEFAULTS["Pd"]
# (decided 2026-12-03). Kept for the Pd colour comparison in examples/.
PD_GREY_OLD = {"fill": "#8da0b5", "edge": "#3f4f60"}
