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

/** Loads the bundled aggregates file. Never throws: failures come back as an error state. */
export async function loadAggregates(): Promise<LoadResult> {
  try {
    const module = await import('virtual:aggregates')
    return parseAggregates(module.default)
  } catch (err) {
    return {
      status: 'error',
      message: 'The aggregates file could not be read.',
      problems: [err instanceof Error ? err.message : String(err)],
    }
  }
}
