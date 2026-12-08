# AI showcase

## Cursor cloud agent (scaffolding)

A Cursor cloud agent generated the front-end scaffold under `app/`, plus the "Run the app" section in `README.md` and this file. It did not touch `core/`, `schema/`, `scripts/`, `.github/`, `.githooks/` or `data/`, and it used only the synthetic fixture.

Generated files:

- Project setup: `app/package.json`, `app/package-lock.json`, `app/index.html`, `app/vite.config.ts`, `app/tsconfig.json`, `app/tsconfig.app.json`, `app/tsconfig.node.json`, `app/eslint.config.js`, `app/.gitignore`
- Entry and config: `app/src/main.tsx`, `app/src/App.tsx`, `app/src/config.ts`, `app/src/vite-env.d.ts`, `app/src/virtual.d.ts`
- Data layer: `app/src/data/types.ts` (types matching the schema), `app/src/data/validate.ts` (runtime required-key and type checks), `app/src/data/load.ts` (typed loader, reads the plugin's single bundled file), `app/src/data/context.ts`, `app/src/data/DataProvider.tsx`
- Build: `app/build/aggregates-plugin.ts` (a small Vite plugin that bundles only the single file named by `AGGREGATES_PATH`, and refuses anything outside `data/`)
- Display helpers: `app/src/format.ts`
- Components: `app/src/components/Layout.tsx` (navigation and synthetic banner), `DataGate.tsx` (loading and error states), `GradeBadge.tsx`, `BssBar.tsx`, `ProbTable.tsx`, `Definitions.tsx` (placeholder text)
- Routes: `app/src/routes/Ledger.tsx`, `Sheet.tsx`, `Review.tsx`, `Todo.tsx`
- Styles: `app/src/styles.css` (plain CSS, responsive to 375 px, print stylesheet for the to-do page)
- Tests: `app/src/data/load.test.ts`, `app/src/test/routes.test.tsx`, `app/src/test/bundle.test.ts` and `app/src/test/bundle-entry.ts` (build check that no other data file reaches the bundle, using throwaway synthetic files in a temp dir), `app/src/test/setup.ts`
- Docs: `AI_SHOWCASE.md`, and the "Run the app" section of `README.md`

### Second pass (finishing the front end)

After merging `main` (guard fixes, method docs, and optional `review.overall` in the schema), the cloud agent finished the front end under `app/`:

- Single-file bundling via `@aggregates`: replaced the virtual-module plugin and `app/src/config.ts` with a `@aggregates` alias in `app/vite.config.ts` resolved from `NF_AGGREGATES` (defaulting to `data/fixtures/sample.synthetic.json`), failing the build if the file does not exist. Added `app/scripts/check-dist.mjs` to `npm run build` to verify `dist/` contains exactly one bundled aggregates file and matches the expected `matchLabel`.
- Schema & review updates: added optional `review.overall` support in `app/src/data/types.ts` and `app/src/data/validate.ts`, rendered the pooled summary line above the Review table, and displayed `"Can't be tested from one match"` with a footnote for 0-tested rows.
- Prep sheet updates: added the full no-history map message (`No earlier games on {map} for {teamScouted} in the data, so the sheet has nothing to say here.`).
- Simulated coach choices: added `app/src/data/choicesContext.ts`, `app/src/data/ChoicesProvider.tsx`, and `app/src/components/SimulatedChoicesBanner.tsx` for per-match Keep/Drop toggles persisted in `localStorage`, `?demo=1` preset loading (carried across Sheet, Review, and Scrim to-do links), the simulated-choices banner, and a Reset choices button.
- Review & Scrim to-do integration: marked dropped lines `"Dropped by coach (simulated)"` (greyed, labels preserved) on Review; filtered Scrim to-do to kept inconsistent/not-tested lines with checkboxes and added a `"Dropped lines"` section at the end, keeping single-page print layout.
- Method page & copy: added `/method` (`app/src/routes/Method.tsx`) and navigation link, updated Ledger lede, Coverage footer, Definitions panel, renamed `"Operator holder"` to `"Operator on the team"`, and added the site footer to every page.
- Accessibility & tests: added `axe-core` checks across all routes and expanded Vitest tests (`app/src/data/load.test.ts`, `app/src/test/routes.test.tsx`, `app/src/test/bundle.test.ts`).
- Node version: added `"engines": {"node": ">=22.12"}` to `app/package.json` and updated `README.md` "Run the app".
