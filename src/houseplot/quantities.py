"""Quantity names with symbol and unit, so the same quantity carries the same axis label in every figure.

Every entry is seeded from a label string that exists in the earlier project figure scripts or their docstrings. Add new quantities here (with the source of the string), not in a script.
"""

# CONFIG ---------------------------------------------------------------------------------------------------------------
# key -> (symbol, unit); the label is "symbol (unit)", with no unit just "symbol"
QUANTITIES = {
    "h2_height": ("H$_2$ height above the top metal layer", "Å"),     # XL_HEIGHT of the reaction-path module
    "energy_rel_pair": ("E − E(adsorbed pair)", "eV"),                # YL_E of the reaction-path module
    "moving_images": ("moving images", None),                         # image-count study
    "sigma_f_max": (r"$\sigma_F^{max}$", "eV/Å"),                     # committee disagreement
    "force_rmse": ("force RMSE", "meV/Å"),                            # 'fine-tuned force RMSE (meV/Å)'
    "energy_rmse": ("energy RMSE", "meV/atom"),                       # 'energy RMSE (meV/atom)'
    "energy_error": ("E error", "meV/atom"),                          # 'E error (meV/atom)'
    "training_frames": ("number of training frames", None),
    "time_ps": ("time", "ps"),                                        # 'time (ps)'
    "temperature_kin": ("T_kin", "K"),                                # 'T_kin (K)'
    "x": ("x", "Å"), "y": ("y", "Å"), "z": ("z", "Å"),                # axis labels of the slab drawings
}


def text(key_or_text: str) -> str:
    """Label for a table key; any other string is taken as a raw label."""
    if key_or_text not in QUANTITIES:
        return key_or_text
    symbol, unit = QUANTITIES[key_or_text]
    return symbol if unit is None else f"{symbol} ({unit})"


def label(ax, x=None, y=None) -> None:
    """Set axis labels from table keys or raw strings."""
    if x is not None:
        ax.set_xlabel(text(x))
    if y is not None:
        ax.set_ylabel(text(y))
