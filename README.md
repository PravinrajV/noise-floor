# Noise Floor

A scouting-honesty tool for VALORANT coaches, built for the Cloud9 x JetBrains "Sky's The Limit" hackathon (Category 1).

Status: private, work in progress.

## Data rules
- This repo never holds hackathon data. The app reads one aggregates file that follows `schema/aggregates.schema.json`.
- `data/fixtures/` holds synthetic numbers only. Real aggregate files are added later on a release branch.
- `scripts/guards/run_all.sh` runs in CI and as a pre-commit hook (`git config core.hooksPath .githooks`): path allowlist, JSON key and size checks, a forbidden-term scan, and a no-raw-data check.

## Run the app
The front end lives in `app/` (Vite, React, TypeScript). It needs Node 22.12 or newer.

```
cd app
npm ci
npm run dev      # local dev server
npm run build    # type-check, production build into app/dist, and check-dist
npm test         # Vitest
npm run lint     # ESLint
```

Set `NF_AGGREGATES` (an absolute path, or a path relative to the repo root) to bundle a specific aggregates file at build time. The default is `data/fixtures/sample.synthetic.json`. The build resolves it through the `@aggregates` alias and runs `app/scripts/check-dist.mjs` to confirm only that single aggregates file is bundled.

## License
MIT, see LICENSE.
