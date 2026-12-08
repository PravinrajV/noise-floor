import type { ExampleLine, Grade, Label, LineType } from './data/types'

export const GRADE_TEXT: Record<Grade, string> = {
  beats_league: 'Beats league',
  no_better: 'No better',
  worse_than_league: 'Worse than league',
  not_enough_data: 'Not enough data',
}

export const LABEL_TEXT: Record<Label, string> = {
  consistent: 'Consistent',
  inconsistent: 'Inconsistent',
  not_tested: 'Not tested',
}

export const LINE_TYPE_TEXT: Record<LineType, string> = {
  pistol_site: 'Pistol round site',
  after_pistol_loss: 'Round after a pistol loss',
  default_20s: 'Default at 20 seconds',
  fav_site_buy: 'Favourite site by buy',
  op_holder: 'Operator on the team',
}

export function lineKey(line: Pick<ExampleLine, 'map' | 'lineType' | 'context'>): string {
  return `${line.map}::${line.lineType}::${line.context}`
}

export function pctNumber(p: number, digits = 0): string {
  return (p * 100).toFixed(digits)
}

export function pct(p: number | undefined, digits = 0): string {
  return p === undefined ? 'n/a' : `${pctNumber(p, digits)}%`
}

export function signedPoints(n: number): string {
  return signed(n * 100, 1)
}

export function signed(n: number, digits = 3): string {
  const s = n.toFixed(digits)
  return n > 0 ? `+${s}` : s
}

export function formatCount(n: number): string {
  return n.toLocaleString('en-US')
}

/** Shows the stored date as is, labelled UTC. No time zone conversion is done. */
export function formatDate(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number)
  const text = new Date(Date.UTC(y, m - 1, d)).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    timeZone: 'UTC',
  })
  return `${text} (UTC)`
}

/** Every map in `maps`, then any other map that has lines, each with its lines (possibly none). */
export function mapsWithLines(lines: ExampleLine[], maps: string[]): [string, ExampleLine[]][] {
  const order = [...maps]
  for (const line of lines) if (!order.includes(line.map)) order.push(line.map)
  return order.map((map): [string, ExampleLine[]] => [map, lines.filter((l) => l.map === map)])
}

/** Groups lines by map in the order given by `maps`, then any other maps in order of appearance. */
export function groupByMap(lines: ExampleLine[], maps: string[]): [string, ExampleLine[]][] {
  const order = [...maps]
  for (const line of lines) if (!order.includes(line.map)) order.push(line.map)
  return order
    .map((map): [string, ExampleLine[]] => [map, lines.filter((l) => l.map === map)])
    .filter(([, group]) => group.length > 0)
}

/** Groups lines by line type, in order of first appearance. */
export function groupByLineType(lines: ExampleLine[]): [LineType, ExampleLine[]][] {
  const types: LineType[] = []
  for (const line of lines) if (!types.includes(line.lineType)) types.push(line.lineType)
  return types.map((t): [LineType, ExampleLine[]] => [t, lines.filter((l) => l.lineType === t)])
}

/** "k of n": how often the sheet's pick showed up in the team's history. */
export function historyText(line: ExampleLine): string {
  const idx = line.classes.indexOf(line.sheetPick)
  const k = idx >= 0 ? line.history.counts[idx] : undefined
  return k === undefined ? `${line.history.n} prior` : `${k} of ${line.history.n}`
}
