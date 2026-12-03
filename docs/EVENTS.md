# Events log

Systematic, append-only record of main project events -- job submissions, results, pulls, decisions, incidents, fixes. Kept uniformly structured on purpose: dense, dated, scannable. Never edit or delete past entries.

Entry format (one per event, newest at the end):

    ## YYYY-MM-DDTHH:MM:SS+TZ — CATEGORY
    one-line summary
      detail lines, indented two spaces

Categories: SUBMIT, RESULT, PULL, DECISION, INCIDENT, FIX, NOTE.
