# Decisions on spec disagreements

Junie's first run of task 01 (session-261208-095428-1mw6) stopped before writing code, as its brief told it to, and reported two places where the prototype and the preregistrations disagree. These are the rulings. Where they depart from the preregistration text, `docs/method/README.md` says so under known limits.

## 1. Bootstrap population
- **Preregistration text:** "resampling scored series with replacement".
- **What the preregistered run did:** resampled only the series that contributed at least one evaluation (ledger) or at least one tested line (review) for the table being computed, in pandas' sorted group order.
- **Ruling:** the core reproduces the run exactly, so the published numbers can be checked. The bootstrap functions take per-series arrays and resample whatever they're given. The callers in `core/` pass the contributing series only, sorted by series id, matching the prototype.
- **Sensitivity check:** passing every scored series (with zeros for the ones that didn't contribute) gives the literal reading of the preregistration. That's computed once in the verification run and reported in `docs/junie-log.md`. It's not a new primary result.

## 2. Review lines with zero occurrences
- **Preregistration text:** a review line exists when the team has 3 or more earlier rounds, and fewer than 2 occurrences in the series means not tested, which includes 0.
- **What the preregistered run did:** the aggregate counts (`all_lines`, `not_tested`, tie counts) only included lines with at least one occurrence. The worked-example code did include zero-occurrence lines.
- **Ruling:** keep both behaviours as they were. Tested-line numbers, shares, differences and intervals are unaffected, because a zero-occurrence line is never tested. The aggregates file doesn't export `all_lines` or `not_tested`. The worked example lists zero-occurrence lines as not tested, as the example code did.
