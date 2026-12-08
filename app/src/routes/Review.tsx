import { DataGate } from '../components/DataGate'
import { LabelBadge } from '../components/GradeBadge'
import { SimulatedChoicesBanner } from '../components/SimulatedChoicesBanner'
import { useChoices } from '../data/choicesContext'
import {
  LINE_TYPE_TEXT,
  formatCount,
  lineKey,
  mapsWithLines,
  pct,
  signedPoints,
} from '../format'

export function Review() {
  const { choices, isDemo } = useChoices()

  return (
    <DataGate>
      {({ example, review }) => {
        const hasUntestable = review.rows.some((r) => r.testedLines === 0)
        return (
          <>
            <h1>Review</h1>
            <SimulatedChoicesBanner />
            <p className="lede">
              {example.matchLabel}, {example.tournament}. Labels are shown as supplied in the data file.
            </p>
            <section aria-labelledby="review-summary">
              <h2 id="review-summary">Share consistent</h2>
              {review.overall && (
                <p className="review-overall">
                  Across {formatCount(review.overall.testedLines)} tested lines, the sheet&apos;s pick was the
                  match&apos;s most common outcome {pct(review.overall.shareSheet, 1)} of the time. A plain
                  league-average guess managed {pct(review.overall.shareLeague, 1)}. Difference:{' '}
                  {signedPoints(review.overall.diff)} points ({signedPoints(review.overall.ciLow)} to{' '}
                  {signedPoints(review.overall.ciHigh)}).
                </p>
              )}
              <div className="table-scroll" tabIndex={0} role="region" aria-label="Review summary, scrollable">
                <table>
                  <caption className="sr-only">
                    Share of tested lines consistent with the match, sheet against league guess
                  </caption>
                  <thead>
                    <tr>
                      <th scope="col">Line</th>
                      <th scope="col" className="num">Sheet</th>
                      <th scope="col" className="num">League guess</th>
                      <th scope="col" className="num">Difference, points (interval)</th>
                      <th scope="col" className="num">Tested lines</th>
                    </tr>
                  </thead>
                  <tbody>
                    {review.rows.map((row) => (
                      <tr key={row.lineType}>
                        <th scope="row">{LINE_TYPE_TEXT[row.lineType]}</th>
                        {row.testedLines === 0 ? (
                          <td colSpan={4} className="muted">
                            Can&apos;t be tested from one match
                          </td>
                        ) : (
                          <>
                            <td className="num">{pct(row.shareSheet)}</td>
                            <td className="num">{pct(row.shareLeague)}</td>
                            <td className="num">
                              {signedPoints(row.diff)}{' '}
                              <span className="muted">
                                ({signedPoints(row.ciLow)} to {signedPoints(row.ciHigh)})
                              </span>
                            </td>
                            <td className="num">{formatCount(row.testedLines)}</td>
                          </>
                        )}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {hasUntestable && (
                <p className="footnote muted">
                  These lines happen at most once per map in a match, so a single match can&apos;t confirm or
                  contradict them.
                </p>
              )}
              <p className="muted">{review.method}</p>
            </section>
            {mapsWithLines(example.lines, example.maps).map(([map, lines]) => (
              <section key={map} aria-labelledby={`review-map-${map}`} className="map-group">
                <h2 id={`review-map-${map}`}>{map}</h2>
                {lines.length === 0 && (
                  <p className="muted">
                    The sheet had no lines on {map} for {example.teamScouted}, so there&apos;s nothing to review here.
                  </p>
                )}
                <ul className="line-list">
                  {lines.map((line) => {
                    const key = lineKey(line)
                    const dropped = choices[key] === 'drop'
                    return (
                      <li key={key} className={`line-card${dropped ? ' line-card-dropped' : ''}`}>
                        <h3>
                          {LINE_TYPE_TEXT[line.lineType]} <span className="muted">({line.context})</span>
                        </h3>
                        {dropped && (
                          <p className="dropped-tag">
                            {isDemo ? 'Dropped by coach (simulated)' : 'Dropped by you'}
                          </p>
                        )}
                        <p>
                          In this match, {line.inMatch.n} observed:{' '}
                          {line.classes.map((cls, i) => `${cls} ${line.inMatch.counts[i] ?? 0}`).join(', ')}
                        </p>
                        <dl className="label-pair">
                          <div>
                            <dt>Sheet ({line.sheetPick})</dt>
                            <dd>
                              <LabelBadge label={line.labelSheet} />
                            </dd>
                          </div>
                          <div>
                            <dt>League guess ({line.leaguePick})</dt>
                            <dd>
                              <LabelBadge label={line.labelLeague} />
                            </dd>
                          </div>
                        </dl>
                      </li>
                    )
                  })}
                </ul>
              </section>
            ))}
          </>
        )
      }}
    </DataGate>
  )
}
