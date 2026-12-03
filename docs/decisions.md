# Decision register: houseplot

The single register of settled decisions (method, scope, conventions, policies). Any other
file that restates a decision links here instead of copying it. This file wins over any
other restatement; within it the newest active decision wins.

**Changing a decision:** add a new entry that supersedes the old one and set the old
entry's status to `superseded by D-MM`; leave its text alone. Never edit silently.
Status words: `active`, `superseded by D-MM`, `reopened`, `provisional`, `OPEN` (a
question that is not decided yet, listed so nobody treats it as settled).

## Entry format

```
### D-NN · Short title — status: active
- **Decided:** YYYY-MM-DD (who decided; where it was said)
- **Decision:** what is settled, in one or two sentences.
- **Why:** the reason, so nobody has to re-litigate it.
- **Evidence:** `path/to/file`, event date, commit.
- **Would reopen if:** the condition, or "-".
- **Caveats / open:** hedges kept as written.
```

Next free id: D-03. Never renumber, never reuse an id.

## Index

| ID | Title | Status | Date |
|---|---|---|---|
| D-01 | House TikZ look and Pd colour | active | 2026-12-03 |
| D-02 | Public package under MIT, pinned by tag | active | 2026-12-03 |

## Decisions

### D-01 · House TikZ look and Pd colour — status: active
- **Decided:** 2026-12-03 (the user, after the four design previews and the Pd side-by-side)
- **Decision:** TikZ schematics use the "recoloured" look: thin black edges, rounded boxes, fills 22 % of a palette
  colour on white, the fill encodes one thing (role styles `hp step`, `hp method`, `hp engine`, `hp record`, `hp user`).
  Accent bars, one-accent and tinted lanes are dropped. Pd is #3f7fbf; the old grey-blue lives only in `legacy.py`.
- **Why:** closest to the existing figures, one source of colour with the data plots.
- **Evidence:** `examples/house_schematic.png`, `examples/pd_colour_comparison.png`.
- **Would reopen if:** -
- **Caveats / open:** -

### D-02 · Public package under MIT, pinned by tag — status: active
- **Decided:** 2026-12-03 (the user)
- **Decision:** houseplot is a public GitHub repository under the MIT licence. Projects and packages depend on it by a
  pinned tag (git URL); a plain install needs only matplotlib, numpy and cycler, heavy parts are extras (`[render]`).
  The repository names no private project, path, machine or person.
- **Why:** one style source that public packages can depend on, without copies that drift.
- **Evidence:** `pyproject.toml`, `LICENSE`, `tests/test_houseplot_package.py`.
- **Would reopen if:** -
- **Caveats / open:** -
