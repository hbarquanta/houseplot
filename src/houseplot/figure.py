"""Figures that look right from the first draft, and saving that refuses a missing caption.

    fig, axes = hp.figure("two_panel")
    hp.panel_labels(axes)
    hp.save(fig, "name", folder, caption="What the figure shows ...")   # name.png, name.pdf, name.caption.md
    hp.figure_info(folder / "name.png")                                    # style version, git hash, caption
"""
import functools
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt

from .style import STYLE_VERSION

# CONFIG ---------------------------------------------------------------------------------------------------------------
# kind -> (figsize in inches, nrows, ncols, gridspec_kw). Sizes occurring in the earlier project figure scripts; the
# "paper_*" widths are the 7.0 in two-column journal width (heights 2.3-2.6 in those scripts).
KINDS = {
    "single": ((6.5, 4.2), 1, 1, {}),                                     # single-panel notebooks
    "wide": ((11.0, 4.2), 1, 2, {}),                                      # two panels side by side
    "two_panel": ((10.5, 3.9), 1, 2, {"width_ratios": [1.25, 1]}),        # energy profiles
    "three_panel": ((11.5, 3.4), 1, 3, {}),                               # image-count study
    "grid_2x3": ((10.5, 6.6), 2, 3, {"height_ratios": [1.25, 1]}),        # three structures above their plots
    "paper_two": ((7.0, 2.4), 1, 2, {}),                                  # two-column journal figure, two panels
    "paper_three": ((7.0, 2.6), 1, 3, {"width_ratios": [1, 1, 1.15]}),    # two-column journal figure, three panels
}
SAVE_DPI = 200                    # png resolution of save
GIT_TIMEOUT_S = 5
PANEL_LABEL_FONTSIZE = 12         # same size as axes.labelsize of the notebook style
LIB_DIR = Path(__file__).resolve().parent.parent


def figure(kind: str = "single", figsize=None, nrows=None, ncols=None, **subplots_kw):
    """(fig, axes) for a named kind; `figsize`/`nrows`/`ncols` override it (any kind, e.g. "single" as a free grid)."""
    if kind not in KINDS:
        raise ValueError(f"unknown figure kind {kind!r}; known: {', '.join(KINDS)}")
    size, nr, nc, grid = KINDS[kind]
    kw = {"gridspec_kw": grid} if grid and nrows is None and ncols is None else {}
    return plt.subplots(nrows or nr, ncols or nc, figsize=figsize or size, **{**kw, **subplots_kw})


def panel_labels(axes, labels=None, fmt="({})") -> None:
    """Letter each panel (a), (b), ... in reading order, above the top-left corner of its axes."""
    flat = list(getattr(axes, "flat", [axes]))
    for ax, lab in zip(flat, labels or "abcdefghijklmnopqrstuvwxyz"):
        ax.text(0.0, 1.02, fmt.format(lab), transform=ax.transAxes, ha="left", va="bottom",
                fontsize=PANEL_LABEL_FONTSIZE, fontweight="bold")


@functools.lru_cache(maxsize=1)
def git_hash() -> str:
    """Short hash of the houseplot checkout this library sits in, "unknown" if git fails."""
    try:
        out = subprocess.run(["git", "-C", str(LIB_DIR), "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                             timeout=GIT_TIMEOUT_S, check=True)
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def save(fig, name: str, folder, caption: str) -> Path:
    """Write <name>.png (200 dpi), <name>.pdf and <name>.caption.md into folder (created); returns the png path.
    The style version and git hash are embedded in the PNG text chunks and the PDF Keywords field."""
    if caption is None or not str(caption).strip():
        raise ValueError(f"save({name!r}): a caption is required (what the figure shows, data source, settings)")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    meta = {"StyleVersion": STYLE_VERSION, "GitCommit": git_hash()}
    fig.savefig(folder / f"{name}.png", dpi=SAVE_DPI, bbox_inches="tight", metadata={**meta, "Caption": " ".join(caption.split())})
    fig.savefig(folder / f"{name}.pdf", bbox_inches="tight", metadata={"Title": name, "Keywords": " ".join(f"{k}={v}" for k, v in meta.items())})
    (folder / f"{name}.caption.md").write_text(caption.strip() + "\n")
    return folder / f"{name}.png"


def figure_info(path) -> dict:
    """{"StyleVersion", "GitCommit", ...} read back from a saved png or pdf."""
    path = Path(path)
    if path.suffix == ".png":
        from PIL import Image
        with Image.open(path) as im:
            return {k: v for k, v in im.text.items() if k in ("StyleVersion", "GitCommit", "Caption")}
    import re
    raw = path.read_bytes()
    return {k: m.group(1).decode() for k in ("StyleVersion", "GitCommit")
            if (m := re.search(k.encode() + rb"=([^\s)]+)", raw))}


provenance = figure_info   # old name, kept for scripts written before 2026-11-29
