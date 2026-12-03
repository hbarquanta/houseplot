# Overlay for skill `logging-project-events` (houseplot)

- Events log: `docs/EVENTS.md` (append-only, union merge via `.gitattributes`).
- No append script yet: add the entry by hand at the END of the file, in exactly this form
  (timestamp from `date --iso-8601=seconds`; details indented two spaces):

      ## 2026-01-31T12:00:00+01:00 — CATEGORY
      one-line summary
        detail line with the real numbers, job ids, paths

  Categories: SUBMIT, RESULT, PULL, DECISION, INCIDENT, FIX, NOTE.
- Write-back targets: DECISION -> `D-NN` in `docs/decisions.md`; INCIDENT -> `L-NN` in
  `docs/lessons.md`; plan/status -> `plan/ROADMAP.md`.
