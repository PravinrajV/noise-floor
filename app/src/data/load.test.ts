import { readFileSync } from 'node:fs'
import path from 'node:path'
import fixture from '../../../data/fixtures/sample.synthetic.json'
import { AGGREGATES_PATH } from '../config'
import { loadAggregates, parseAggregates } from './load'

describe('loader', () => {
  it('loads the file named by AGGREGATES_PATH', async () => {
    const onDisk = JSON.parse(readFileSync(path.resolve(import.meta.dirname, '..', AGGREGATES_PATH), 'utf-8'))
    const result = await loadAggregates()
    expect(result.status).toBe('ready')
    if (result.status === 'ready') expect(result.data).toEqual(onDisk)
  })

  it('accepts the fixture object', () => {
    expect(parseAggregates(fixture).status).toBe('ready')
  })

  it('returns the error state for a malformed object', () => {
    const broken = { ...fixture } as Record<string, unknown>
    delete broken.ledger
    const result = parseAggregates(broken)
    expect(result.status).toBe('error')
    if (result.status === 'error') {
      expect(result.problems.join('\n')).toContain('file.ledger: required key is missing')
    }
  })

  it('flags wrong types and values deep in the file', () => {
    const copy = JSON.parse(JSON.stringify(fixture))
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
