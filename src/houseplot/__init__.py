"""houseplot: one house style for all projects, data figures and structure figures in one library.

    import houseplot as hp            # pip install -e <houseplot repo>
    hp.set_style()
    fig, ax = hp.figure("single")
    hp.label(ax, x="h2_height", y="energy_rel_pair")
    hp.save(fig, "name", folder, caption="...")      # a caption is mandatory

TikZ colours and styles from the same palette: `python -m houseplot.tikz` (see tikz.py).
PCA figures: `hp.pca.explained_variance(ax, ratios)`, `hp.pca.cluster_map(ax, features, labels, picks=...)`.
Structure renders: `hp.render.render(...)`, `hp.render.reaction_panel(...)` (needs OVITO; imported only when called).
"""
from . import elements, palette, pca, render
from .figure import figure, figure_info, panel_labels, provenance, save
from .quantities import label
from .roles import groups, register_roles, role
from .style import STYLE_VERSION, finish, legend, rc_params, set_style

__all__ = ["elements", "palette", "pca", "render", "figure", "panel_labels", "figure_info", "provenance", "save", "label", "groups",
           "register_roles", "role", "STYLE_VERSION", "finish", "legend", "rc_params", "set_style"]
