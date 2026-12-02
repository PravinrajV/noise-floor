/**
 * The one place that decides which aggregates file the app shows.
 * The path is relative to this folder and must name one .json file under the repo's `data/` folder.
 * The build bundles that single file and nothing else from `data/`.
 * The default is the synthetic fixture.
 */
export const AGGREGATES_PATH = '../../data/fixtures/sample.synthetic.json'
