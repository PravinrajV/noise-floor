import fixture from '@aggregates'
import { loadAggregates, parseAggregates } from './load'

describe('loader', () => {
  it('loads the configured file through the @aggregates alias', async () => {
    const result = await loadAggregates()
    expect(result.status).toBe('ready')
    if (result.status === 'ready') {
      expect(result.data).toEqual(fixture)
    }
  })

  it('accepts the fixture object with optional review.overall', () => {
    expect(parseAggregates(fixture).status).toBe('ready')
  })

  it('accepts a valid object without review.overall', () => {
    const copy = structuredClone(fixture) as Record<string, unknown>
    const review = copy.review as Record<string, unknown>
    delete review.overall
    expect(parseAggregates(copy).status).toBe('ready')
  })

  it('rejects a malformed review.overall object', () => {
    const copy = structuredClone(fixture) as Record<string, unknown>
    const review = copy.review as Record<string, unknown>
    review.overall = { testedLines: 10 }
    const result = parseAggregates(copy)
    expect(result.status).toBe('error')
    if (result.status === 'error') {
      expect(result.problems.join('\n')).toContain('review.overall.series: required key is missing')
    }
  })

  it('returns the error state for a malformed object', () => {
    const broken = { ...(fixture as Record<string, unknown>) }
    delete broken.ledger
    const result = parseAggregates(broken)
    expect(result.status).toBe('error')
    if (result.status === 'error') {
      expect(result.problems.join('\n')).toContain('file.ledger: required key is missing')
    }
  })

  it('flags wrong types and values deep in the file', () => {
    const copy = structuredClone(fixture) as {
      example: { lines: { grade: string }[] }
      ledger: { rows: { bss: unknown }[] }
    }
    copy.example.lines[0].grade = 'great'
    copy.ledger.rows[0].bss = 'high'
    const result = parseAggregates(copy)
    expect(result.status).toBe('error')
    if (result.status === 'error') {
      expect(result.problems).toEqual(
        expect.arrayContaining([
          expect.stringContaining('example.lines[0].grade'),
          expect.stringContaining('ledger.rows[0].bss'),
        ]),
      )
    }
  })

  it('rejects values that are not objects', () => {
    expect(parseAggregates(null).status).toBe('error')
    expect(parseAggregates('text').status).toBe('error')
  })
})
