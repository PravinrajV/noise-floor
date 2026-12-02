/** Slot for the short definitions panel. Placeholder wording until the real text is supplied. */
export function Definitions() {
  return (
    <details className="definitions">
      <summary>Definitions</summary>
      <dl>
        <dt>BSS</dt>
        <dd>Placeholder: how much better a line's forecast scores than the plain league-average guess. Zero means no better.</dd>
        <dt>Interval</dt>
        <dd>Placeholder: the range of BSS values that the data cannot rule out.</dd>
        <dt>Evaluations and series</dt>
        <dd>Placeholder: how many forecasts were scored, and how many series they came from.</dd>
        <dt>Grade</dt>
        <dd>Placeholder: a plain-words reading of where the interval sits against zero.</dd>
      </dl>
    </details>
  )
}
