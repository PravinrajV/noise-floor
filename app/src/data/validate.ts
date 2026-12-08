import type { Aggregates } from './types'

const LINE_TYPES = ['pistol_site', 'after_pistol_loss', 'default_20s', 'fav_site_buy', 'op_holder']
const GRADES = ['beats_league', 'no_better', 'worse_than_league', 'not_enough_data']
const LABELS = ['consistent', 'inconsistent', 'not_tested']

type Obj = Record<string, unknown>

function isObj(v: unknown): v is Obj {
  return typeof v === 'object' && v !== null && !Array.isArray(v)
}

class Check {
  readonly errors: string[] = []

  object(v: unknown, path: string, required: string[]): v is Obj {
    if (!isObj(v)) {
      this.errors.push(`${path}: expected an object`)
      return false
    }
    for (const key of required) {
      if (!(key in v)) this.errors.push(`${path}.${key}: required key is missing`)
    }
    return required.every((key) => key in v)
  }

  string(v: unknown, path: string) {
    if (typeof v !== 'string') this.errors.push(`${path}: expected a string`)
  }

  number(v: unknown, path: string) {
    if (typeof v !== 'number' || !Number.isFinite(v)) this.errors.push(`${path}: expected a number`)
  }

  integer(v: unknown, path: string) {
    if (typeof v !== 'number' || !Number.isInteger(v) || v < 0) {
      this.errors.push(`${path}: expected a non-negative integer`)
    }
  }

  oneOf(v: unknown, path: string, allowed: string[]) {
    if (typeof v !== 'string' || !allowed.includes(v)) {
      this.errors.push(`${path}: expected one of ${allowed.join(', ')}`)
    }
  }

  array(v: unknown, path: string, each: (item: unknown, itemPath: string) => void) {
    if (!Array.isArray(v)) {
      this.errors.push(`${path}: expected an array`)
      return
    }
    v.forEach((item, i) => each(item, `${path}[${i}]`))
  }

  counts(v: unknown, path: string) {
    if (!this.object(v, path, ['n', 'counts'])) return
    this.integer(v.n, `${path}.n`)
    this.array(v.counts, `${path}.counts`, (c, p) => this.integer(c, p))
  }

  probs(v: unknown, path: string) {
    this.array(v, path, (p, ip) => {
      if (typeof p !== 'number' || p < 0 || p > 1) this.errors.push(`${ip}: expected a number from 0 to 1`)
    })
  }
}

/** Returns a list of problems. An empty list means the value has every required key with the right type. */
export function validateAggregates(raw: unknown): string[] {
  const c = new Check()
  if (!c.object(raw, 'file', ['schemaVersion', 'kind', 'synthetic', 'source', 'ledger', 'coverage', 'example', 'review'])) {
    return c.errors
  }
  if (raw.schemaVersion !== '1') c.errors.push('schemaVersion: expected "1"')
  if (raw.kind !== 'noise-floor-aggregates') c.errors.push('kind: expected "noise-floor-aggregates"')
  if (typeof raw.synthetic !== 'boolean') c.errors.push('synthetic: expected true or false')

  if (c.object(raw.source, 'source', ['label', 'note'])) {
    c.string(raw.source.label, 'source.label')
    c.string(raw.source.note, 'source.note')
  }

  if (c.object(raw.ledger, 'ledger', ['method', 'rows'])) {
    c.string(raw.ledger.method, 'ledger.method')
    c.array(raw.ledger.rows, 'ledger.rows', (row, p) => {
      if (!c.object(row, p, ['lineType', 'label', 'evaluations', 'series', 'bss', 'ciLow', 'ciHigh', 'grade'])) return
      c.oneOf(row.lineType, `${p}.lineType`, LINE_TYPES)
      c.string(row.label, `${p}.label`)
      c.integer(row.evaluations, `${p}.evaluations`)
      c.integer(row.series, `${p}.series`)
      c.number(row.bss, `${p}.bss`)
      c.number(row.ciLow, `${p}.ciLow`)
      c.number(row.ciHigh, `${p}.ciHigh`)
      c.oneOf(row.grade, `${p}.grade`, GRADES)
    })
  }

  if (c.object(raw.coverage, 'coverage', ['seriesTotal', 'seriesWithEnough', 'threshold', 'median'])) {
    c.integer(raw.coverage.seriesTotal, 'coverage.seriesTotal')
    c.integer(raw.coverage.seriesWithEnough, 'coverage.seriesWithEnough')
    c.integer(raw.coverage.threshold, 'coverage.threshold')
    c.number(raw.coverage.median, 'coverage.median')
  }

  if (
    c.object(raw.example, 'example', [
      'matchLabel', 'date', 'tournament', 'teamScouted', 'teamPreparing', 'maps', 'lines',
    ])
  ) {
    const ex = raw.example
    c.string(ex.matchLabel, 'example.matchLabel')
    if (typeof ex.date !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(ex.date)) {
      c.errors.push('example.date: expected YYYY-MM-DD')
    }
    c.string(ex.tournament, 'example.tournament')
    c.string(ex.teamScouted, 'example.teamScouted')
    c.string(ex.teamPreparing, 'example.teamPreparing')
    c.array(ex.maps, 'example.maps', (m, p) => c.string(m, p))
    c.array(ex.lines, 'example.lines', (line, p) => {
      const keys = [
        'lineType', 'map', 'context', 'classes', 'history', 'teamProb', 'leagueProb',
        'sheetPick', 'leaguePick', 'inMatch', 'labelSheet', 'labelLeague', 'grade',
      ]
      if (!c.object(line, p, keys)) return
      c.oneOf(line.lineType, `${p}.lineType`, LINE_TYPES)
      c.string(line.map, `${p}.map`)
      c.string(line.context, `${p}.context`)
      c.array(line.classes, `${p}.classes`, (k, kp) => c.string(k, kp))
      c.counts(line.history, `${p}.history`)
      c.probs(line.teamProb, `${p}.teamProb`)
      c.probs(line.leagueProb, `${p}.leagueProb`)
      c.string(line.sheetPick, `${p}.sheetPick`)
      c.string(line.leaguePick, `${p}.leaguePick`)
      c.counts(line.inMatch, `${p}.inMatch`)
      c.oneOf(line.labelSheet, `${p}.labelSheet`, LABELS)
      c.oneOf(line.labelLeague, `${p}.labelLeague`, LABELS)
      c.oneOf(line.grade, `${p}.grade`, GRADES)
    })
  }

  if (c.object(raw.review, 'review', ['method', 'rows'])) {
    c.string(raw.review.method, 'review.method')
    c.array(raw.review.rows, 'review.rows', (row, p) => {
      const keys = [
        'lineType', 'testedLines', 'series', 'consistentSheet', 'consistentLeague',
        'shareSheet', 'shareLeague', 'diff', 'ciLow', 'ciHigh',
      ]
      if (!c.object(row, p, keys)) return
      c.oneOf(row.lineType, `${p}.lineType`, LINE_TYPES)
      for (const k of ['testedLines', 'series', 'consistentSheet', 'consistentLeague']) c.integer(row[k], `${p}.${k}`)
      for (const k of ['shareSheet', 'shareLeague', 'diff', 'ciLow', 'ciHigh']) c.number(row[k], `${p}.${k}`)
    })
    if (raw.review.overall !== undefined) {
      const overallKeys = ['testedLines', 'series', 'shareSheet', 'shareLeague', 'diff', 'ciLow', 'ciHigh']
      if (c.object(raw.review.overall, 'review.overall', overallKeys)) {
        const ov = raw.review.overall
        c.integer(ov.testedLines, 'review.overall.testedLines')
        c.integer(ov.series, 'review.overall.series')
        for (const k of ['shareSheet', 'shareLeague', 'diff', 'ciLow', 'ciHigh']) {
          c.number(ov[k], `review.overall.${k}`)
        }
      }
    }
  }

  return c.errors
}

export function isAggregates(raw: unknown): raw is Aggregates {
  return validateAggregates(raw).length === 0
}
