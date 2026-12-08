// Hand-written to match schema/aggregates.schema.json exactly.

export type LineType =
  | 'pistol_site'
  | 'after_pistol_loss'
  | 'default_20s'
  | 'fav_site_buy'
  | 'op_holder'

export type Grade = 'beats_league' | 'no_better' | 'worse_than_league' | 'not_enough_data'

export type Label = 'consistent' | 'inconsistent' | 'not_tested'

export interface Counts {
  n: number
  counts: number[]
}

export interface Source {
  label: string
  note: string
}

export interface LedgerRow {
  lineType: LineType
  label: string
  evaluations: number
  series: number
  bss: number
  ciLow: number
  ciHigh: number
  grade: Grade
}

export interface Ledger {
  method: string
  rows: LedgerRow[]
}

export interface Coverage {
  seriesTotal: number
  seriesWithEnough: number
  threshold: number
  median: number
}

export interface ExampleLine {
  lineType: LineType
  map: string
  context: string
  classes: string[]
  history: Counts
  teamProb: number[]
  leagueProb: number[]
  sheetPick: string
  leaguePick: string
  inMatch: Counts
  labelSheet: Label
  labelLeague: Label
  grade: Grade
}

export interface Example {
  matchLabel: string
  date: string
  tournament: string
  teamScouted: string
  teamPreparing: string
  maps: string[]
  lines: ExampleLine[]
}

export interface ReviewRow {
  lineType: LineType
  testedLines: number
  series: number
  consistentSheet: number
  consistentLeague: number
  shareSheet: number
  shareLeague: number
  diff: number
  ciLow: number
  ciHigh: number
}

export interface ReviewOverall {
  testedLines: number
  series: number
  shareSheet: number
  shareLeague: number
  diff: number
  ciLow: number
  ciHigh: number
}

export interface Review {
  method: string
  rows: ReviewRow[]
  overall?: ReviewOverall
}

export interface Aggregates {
  schemaVersion: '1'
  kind: 'noise-floor-aggregates'
  synthetic: boolean
  source: Source
  ledger: Ledger
  coverage: Coverage
  example: Example
  review: Review
}
