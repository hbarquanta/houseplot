# houseplot — context for Claude

One house plot style for all projects: palette, element colours, matplotlib style, structure renders and TikZ colours from one source.

This file is the **map and the hard rules only**: short, no narrative, no status. Everything
else is one link away. How I work in every project: the user-level rules in
`~/.claude/CLAUDE.md` (they apply here; where this file and they disagree on a project
matter, this file wins). Shared skills (`starting-session`, `keeping-project-state`,
`logging-project-events`, `closing-session`, `worldmap`, ...) live in the user's shared setup repository;
repo-specific facts for a skill are in `.claude/skill-notes/<skill>.md`.

**Start of any task:** read `plan/ROADMAP.md` (where the project stands), the latest file in
`.claude/handoffs/`, and the skill that matches the task.

## Where things live (one home per kind; link, never copy)

| Kind of knowledge | Home | Written by |
|---|---|---|
| Rules and map | this file | by hand |
| Where the project stands (one page, rewritten in place) | [`plan/ROADMAP.md`](plan/ROADMAP.md) | skill `keeping-project-state` |
| Settled decisions, `D-NN` (supersede, never edit silently) | [`docs/decisions.md`](docs/decisions.md) | skill `keeping-project-state` |
| Lessons from mistakes, `L-NN` (generic ones are `G-NN` in the shared setup) | [`docs/lessons.md`](docs/lessons.md) | skill `closing-session` |
| Dated events, append-only | [`docs/EVENTS.md`](docs/EVENTS.md) | skill `logging-project-events` |
| Handovers, one place | `.claude/handoffs/YYYY-MM-DD_<topic>.md` | skill `closing-session` |
| Repo facts for a shared skill | `.claude/skill-notes/<skill>.md` | by hand |
| Checks | `ci_local.sh` | by hand |
| Results record | not applicable (a library) | by hand |

Placement rule: checkable by code and costly if missed -> a script guard or a `Match:` line
in `docs/lessons.md`; every session must know it -> here (one line + link); a decision ->
`docs/decisions.md`; something happened -> `docs/EVENTS.md`; the project state changed ->
`plan/ROADMAP.md`. Never create a parallel home.

## Hard rules for this project

1. Colour hex values live only in `src/houseplot/palette.toml` (palette), `elements.py` (atoms) and `legacy.py` (old
   reproductions); everything else refers to a palette NAME (user decision 2026-12-02: the palette of the data plots is
   the single source, TikZ included).
2. `src/houseplot/tex/*` is generated: change the palette or `tikz.py`, then `python -m houseplot.tikz`; a test fails
   when the committed copy is stale.

## Core facts

- Package in `src/houseplot/` (its own repository since 2026-12-02; public, MIT licence, since 2026-12-03).
- TikZ: `houseplot_colors.tex` (hp<Name>, hp<Name>Fill, hpEl<Symbol>) and `houseplot_tikz.sty` (role styles
  `hp step`, `hp method`, `hp engine`, `hp record`, `hp user` from `roles.GROUPS["schematic"]`; `hp box`,
  `hp fill=<Name>`, `hp planned`, `hp arrow`, `hp line`, `hp key`), source `tikz.py`. House look: [D-01](docs/decisions.md).
- Examples: `examples/` (the house schematic and the Pd colour comparison; source, `.pdf`, `.png`, one caption each).
- Environment: a venv with Python 3.12, matplotlib 3.10.8 (OVITO 3.17.2 for renders); `HOUSEPLOT_PY` points
  `ci_local.sh` at it.
