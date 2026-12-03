"""Role groups: a role name (what a colour MEANS in a figure) maps to a palette NAME, never to a hex.

    hp.role("model", "round 2")  ->  the hex of BLUE
"""
from . import palette
from .legacy import FUNCTIONAL_LEGACY

# CONFIG ---------------------------------------------------------------------------------------------------------------
GROUPS = {
    # MODEL_COLORS of an earlier style module: foundation model, active-learning rounds, ACE, reference
    "model": {"foundation": "MUTED", "round 1": "LIGHT_BLUE", "round 2": "BLUE", "ACE": "ORANGE", "reference": "INK"},
    # PAPER_COLORS of journal figure scripts
    "paper": {"foundation": "INK", "fine-tuned": "ORANGE", "fine-tuned, no H data": "LIGHT_ORANGE",
              "setting": "ORANGE", "setting2": "INK2"},
    # colour = model family, shade = variant
    "model_family": {"zero_shot": "MUTED", "finetuned": "BLUE", "finetuned_t0": "MID_BLUE", "finetuned_2nd": "DARK_BLUE",
             "scratch_new": "VIOLET", "scratch_old": "LIGHT_VIOLET", "ace": "ORANGE", "ace_baseline": "LIGHT_ORANGE",
             "ace_second": "DARK_ORANGE", "reference": "INK", "teacher": "INK", "ns_frames": "AQUA"},
    # The old functional colours (blue 2f6fb5 / orange e08a2e in legacy.py) are not palette colours. Switching to the palette is a visible
    # change of the same hue: hse06 stays blue and pbe stays orange. The old values live in "functional_legacy".
    "functional": {"hse06": "BLUE", "pbe": "ORANGE", "reference": "INK"},
    # data-coverage plots: where the frames come from. NS is green as in model_family (2026-11-14); JLD2 moved from
    # green to violet so the two do not collide.
    "frame_source": {"Gen0": "BLUE", "ODF": "ORANGE", "JLD2": "VIOLET", "NS": "AQUA"},
    # --- added 2026-11-15 (pile 2 of plan/reviews/2026-11-14_houseplot-open-colours.md) ---
    # temperatures of the TTM / MDEF runs (T_el was WARN and T_ph blue in 2TM/01 already)
    "temperature": {"electrons": "WARN", "phonons": "BLUE", "metal": "AQUA", "H": "VIOLET"},
    # MD conditions (thermostat temperature); cold to hot = ink, grey, red as before
    "md_condition": {"300 K": "INK", "800 K": "MUTED", "1500 K": "WARN"},
    # outcome of a calculation or test; the first three as in the earlier progress views (worked, partial, failed)
    "outcome": {"converged": "AQUA", "partial": "BLUE", "failed": "ORANGE", "cancelled": "INK2", "open": "MUTED",
                "superseded": "LIGHT_VIOLET"},
    # structure class and cluster size class (metal atoms); hues of the size classes as before
    "structure": {"cluster": "BLUE", "slab": "ORANGE", "bulk": "AQUA"},
    "size": {"55": "BLUE", "225": "ORANGE", "459": "VIOLET"},
    # surface facet and slab size
    "facet": {"100": "BLUE", "110": "ORANGE", "111": "AQUA", "211": "VIOLET"},
    "slab_size": {"3x3x6": "BLUE", "4x4x6": "ORANGE"},
    # reference sets drawn over our data in the selection analysis
    "overlay": {"H-Cu OOD": "WARN", "OMat24": "VIOLET"},
    # --- added 2026-12-03: boxes of the TikZ schematics (fill = palette FILL_FRACTION of the colour; houseplot.tikz
    # writes one style `hp <role>` per entry). Roles of the one-round active-learning schematic, the house reference.
    "schematic": {"step": "BLUE", "method": "AQUA", "engine": "VIOLET", "record": "MUTED", "user": "ORANGE"},
}

_registered: dict[str, dict[str, str]] = {name: dict(m) for name, m in GROUPS.items()}


def _check(group: str, mapping: dict) -> None:
    for key, value in mapping.items():
        if value not in palette.PALETTE:
            raise ValueError(f"role {group!r}/{key!r}: {value!r} is not a palette NAME (raw hex values are not allowed; "
                             f"known names: {', '.join(palette.PALETTE)})")


def register_roles(group: str, mapping: dict) -> None:
    """Add (or replace) a project's role group. Every value must be a palette name."""
    _check(group, mapping)
    _registered[group] = dict(mapping)


def groups() -> list:
    return list(_registered) + ["functional_legacy"]


def role(group: str, name: str) -> str:
    """Hex of the role `name` in `group`."""
    if group == "functional_legacy":
        table = {**FUNCTIONAL_LEGACY, "reference": palette.INK}
        return _lookup(group, name, table)
    if group not in _registered:
        raise KeyError(f"unknown role group {group!r}; known: {', '.join(groups())}")
    return palette.get(_lookup(group, name, _registered[group]))


def _lookup(group, name, table):
    try:
        return table[name]
    except KeyError:
        raise KeyError(f"role group {group!r} has no role {name!r}; known: {', '.join(table)}") from None
