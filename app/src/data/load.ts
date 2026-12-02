import { AGGREGATES_PATH } from '../config'
import type { Aggregates } from './types'
import { validateAggregates } from './validate'

export type LoadResult =
  | { status: 'ready'; data: Aggregates }
  | { status: 'error'; message: string; problems: string[] }

// Only files under data/ can be bundled; AGGREGATES_PATH picks one of them.
const bundled = import.meta.glob('../../../data/{fixtures,aggregates}/*.json', {
  import: 'default',
}) as Record<string, () => Promise<unknown>>

/** Checks an already-parsed value and returns either the typed data or an error state. */
export function parseAggregates(raw: unknown): LoadResult {
  const problems = validateAggregates(raw)
  if (problems.length > 0) {
    return {
      status: 'error',
      message: 'The aggregates file is malformed.',
      problems,
    }
  }
  return { status: 'ready', data: raw as Aggregates }
}

/** Loads the file named by AGGREGATES_PATH. Never throws: failures come back as an error state. */
export async function loadAggregates(path: string = AGGREGATES_PATH): Promise<LoadResult> {
  const importer = bundled[path]
  if (!importer) {
    return {
      status: 'error',
      message: 'The aggregates file could not be found.',
      problems: [`No bundled file at ${path}`],
    }
  }
  try {
    return parseAggregates(await importer())
  } catch (err) {
    return {
      status: 'error',
      message: 'The aggregates file could not be read.',
      problems: [err instanceof Error ? err.message : String(err)],
    }
  }
}
