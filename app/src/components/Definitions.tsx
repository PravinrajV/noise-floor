export function Definitions() {
  return (
    <details className="definitions">
      <summary>Definitions</summary>
      <dl>
        <dt>BSS</dt>
        <dd>
          Brier skill score. 0 means no better than the league rate, above 0 means better, below 0 means worse.
        </dd>
        <dt>Interval</dt>
        <dd>
          The range a 95% bootstrap over matches can&apos;t rule out. If it crosses 0, the line type can&apos;t be
          told apart from the league rate.
        </dd>
        <dt>Evaluations and series</dt>
        <dd>How many forecasts were scored, and how many matches they came from.</dd>
        <dt>Grade</dt>
        <dd>
          Beats league if the whole interval is above 0. Worse than league if it&apos;s all below 0. No better if
          it crosses 0. Not enough data if fewer than 1,900 of the 2,000 resamples could be scored, so there&apos;s
          no interval.
        </dd>
      </dl>
    </details>
  )
}
