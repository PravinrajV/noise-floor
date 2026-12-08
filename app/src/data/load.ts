import rawAggregates from '@aggregates'
import type { Aggregates } from './types'
import { validateAggregates } from './validate'

export type LoadResult =
  | { status: 'ready'; data: Aggregates }
  | { status: 'error'; message: string; problems: string[] }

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

/** Loads the bundled aggregates file via the @aggregates alias. Never throws. */
export async function loadAggregates(): Promise<LoadResult> {
  return parseAggregates(rawAggregates)
}
