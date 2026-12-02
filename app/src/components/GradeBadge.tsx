import type { Grade, Label } from '../data/types'
import { GRADE_TEXT, LABEL_TEXT } from '../format'

const GRADE_MARK: Record<Grade, string> = {
  beats_league: '▲',
  no_better: '■',
  worse_than_league: '▼',
  not_enough_data: '?',
}

const LABEL_MARK: Record<Label, string> = {
  consistent: '✓',
  inconsistent: '✗',
  not_tested: '–',
}

export function GradeBadge({ grade }: { grade: Grade }) {
  return (
    <span className={`badge badge-${grade}`}>
      <span aria-hidden="true">{GRADE_MARK[grade]}</span> {GRADE_TEXT[grade]}
    </span>
  )
}

export function LabelBadge({ label }: { label: Label }) {
  return (
    <span className={`badge badge-${label}`}>
      <span aria-hidden="true">{LABEL_MARK[label]}</span> {LABEL_TEXT[label]}
    </span>
  )
}
