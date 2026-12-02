/**
 * The one place that decides which aggregates file the app shows.
 * The path is relative to this file and must sit under the repo's `data/` folder.
 * The default is the synthetic fixture, bundled at build time.
 */
export const AGGREGATES_PATH = '../../../data/fixtures/sample.synthetic.json'
