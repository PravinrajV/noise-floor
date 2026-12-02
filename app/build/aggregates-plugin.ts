import path from 'node:path'
import fs from 'node:fs'
import type { Plugin } from 'vite'

const VIRTUAL_ID = 'virtual:aggregates'
const RESOLVED_ID = `\0${VIRTUAL_ID}`

export interface AggregatesPluginOptions {
  /** Absolute path of the single aggregates file to bundle. */
  file: string
  /** Folder the file must live in. Anything outside it is refused. */
  dataRoot: string
}

/**
 * Exposes exactly one JSON file as `virtual:aggregates`. No glob is involved, so
 * no other file in the data folder can reach the bundle.
 */
export function aggregatesPlugin({ file, dataRoot }: AggregatesPluginOptions): Plugin {
  const abs = path.resolve(file)
  const root = path.resolve(dataRoot) + path.sep
  return {
    name: 'noise-floor-aggregates',
    buildStart() {
      if (!abs.startsWith(root) || path.extname(abs) !== '.json') {
        this.error(`AGGREGATES_PATH must name a .json file under ${dataRoot}, got ${abs}`)
      }
      if (!fs.existsSync(abs)) this.error(`AGGREGATES_PATH points at a missing file: ${abs}`)
    },
    resolveId(source) {
      return source === VIRTUAL_ID ? RESOLVED_ID : undefined
    },
    load(id) {
      if (id !== RESOLVED_ID) return undefined
      this.addWatchFile(abs)
      return `import data from ${JSON.stringify(abs)}\nexport default data\n`
    },
  }
}
