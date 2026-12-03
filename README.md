# houseplot

One house plot style for all projects: palette, element colours, matplotlib style, structure renders and TikZ colours from one source.

## Layout
Rules and map for Claude sessions: `CLAUDE.md`. Plan and state: `plan/ROADMAP.md`. Decisions, lessons, events: `docs/`.

## Checks
`./ci_local.sh` runs the same checks as GitHub CI (`.github/workflows/ci.yml`): ruff on the changed Python files and
pytest with a coverage report. Pinned CI packages: `requirements-ci.txt`. A red run on `main` opens the issue
"CI red on main" (label `ci-red`), which closes itself on the next green run.

## Install
`pip install "houseplot @ git+https://github.com/hbarquanta/houseplot@v0.1.0"` (pin a tag). A plain install needs only
matplotlib, numpy and cycler; `houseplot[render]` adds OVITO, ASE and Pillow for the structure renders (`houseplot.render`,
imported only when called). For development: `pip install -e .` into the Python of the project that plots.

The checks need a Python with pytest and matplotlib: `HOUSEPLOT_PY=<venv>/bin/python ./ci_local.sh` (default `python3`).
Versions the tests ran with: `requirements-ci.txt`.

## Licence
MIT, see `LICENSE`.

## TikZ
`python -m houseplot.tikz [FOLDER]` writes `houseplot_colors.tex` and `houseplot_tikz.sty` from the palette (committed
copy: `src/houseplot/tex/`). In a document: `\usepackage{houseplot_tikz}` with that folder on `TEXINPUTS` (or the two
files written next to the figure). Boxes take a role style (`hp step`, `hp method`, `hp engine`, `hp record`, `hp user`)
or `hp box, hp fill=<Colour>`; every fill is 22 % of a palette colour on white. Example: `examples/house_schematic.tex`
(build with `examples/build.sh`).
