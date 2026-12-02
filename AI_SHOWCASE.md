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
