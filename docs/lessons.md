# Lessons register: houseplot

One entry per lesson from a mistake or a correction, keyed by the action that triggers it.
Ids are `L-NN` (project) here; lessons that hold in every project are `G-NN` in
the shared setup's `docs/lessons.md` and are not copied here. Both are surfaced at the moment of
the action by the hook `lessons-at-action.py` of the shared setup.

- **Escalation.** 1st occurrence: a rule line is enough. 2nd occurrence: add a `Match:`
  line (the hook then fires on the action) or propose a script guard.
- **Adding.** Append with the next free id; never renumber, never reuse. If the action
  already has a lesson, add the occurrence to that entry.
- **Provenance.** Keep hedges as written ("likely", "not verified").

## Entry format (read by the hook; keep these exact field names)

```
### L-NN · Short title
- **Trigger:** the action that should make you think of this.
- **Rule:** what to do instead, one or two sentences.
- **Match:** bash `python regex`; path `python regex`
- **Occurrences:**
  - YYYY-MM-DD: what happened.
```

The heading must be `### L-NN · title` (a middle dot). `Match:` is optional; items are
`bash` / `path` (surface the lesson) or `deny-bash` / `deny-path` (block the action),
each followed by a backticked regex (case-insensitive). Only add `Match:` when the regex
cannot misfire.

Next free id: L-01.

## Lessons

<!-- no lessons yet -->
<!-- Delete the marker line above when you add the first lesson. -->
