# Task 01, follow-up prompt (same session)

Thanks for stopping. Both disagreements are settled in `docs/junie-tasks/decisions.md`. Read it, then do task 01 as written in `docs/junie-tasks/01-core-forecasts-and-labels.md`:

- The bootstrap functions resample exactly the per-series arrays they're given, in the given order, with the prototype's draw order. Don't filter or pad inside them.
- Add a test that shows a zero-contribution series passed in changes the draws, so the caller controls the population.
- Everything else in the brief stands, including the Done-when list. Commit, don't push.
