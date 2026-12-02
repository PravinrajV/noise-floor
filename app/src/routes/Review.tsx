import { DataGate } from '../components/DataGate'
import { LabelBadge } from '../components/GradeBadge'
import { LINE_TYPE_TEXT, groupByMap, pct, signed } from '../format'

export function Review() {
  return (
    <DataGate>
      {({ example, review }) => (
        <>
          <h1>Review</h1>
          <p className="lede">
            {example.matchLabel}, {example.tournament}. Labels are shown as supplied in the data file.
          </p>
          <section aria-labelledby="review-summary">
            <h2 id="review-summary">Share consistent</h2>
            <div className="table-scroll" tabIndex={0} role="region" aria-label="Review summary, scrollable">
              <table>
                <caption className="sr-only">Share of tested lines consistent with the match, sheet against league guess</caption>
                <thead>
                  <tr>
                    <th scope="col">Line</th>
                    <th scope="col" className="num">Sheet</th>
                    <th scope="col" className="num">League guess</th>
                    <th scope="col" className="num">Difference (interval)</th>
                    <th scope="col" className="num">Tested lines</th>
                  </tr>
                </thead>
                <tbody>
                  {review.rows.map((row) => (
                    <tr key={row.lineType}>
                      <th scope="row">{LINE_TYPE_TEXT[row.lineType]}</th>
                      {row.testedLines === 0 ? (
                        <td colSpan={4} className="muted">
                          No tested lines
                        </td>
                      ) : (
                        <>
                          <td className="num">{pct(row.shareSheet)}</td>
                          <td className="num">{pct(row.shareLeague)}</td>
                          <td className="num">
                            {signed(row.diff)} <span className="muted">({signed(row.ciLow)} to {signed(row.ciHigh)})</span>
                          </td>
                          <td className="num">{row.testedLines}</td>
                        </>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="muted">{review.method}</p>
          </section>
          {groupByMap(example.lines, example.maps).map(([map, lines]) => (
            <section key={map} aria-labelledby={`review-map-${map}`} className="map-group">
              <h2 id={`review-map-${map}`}>{map}</h2>
              <ul className="line-list">
                {lines.map((line) => (
                  <li key={`${line.map}-${line.lineType}-${line.context}`} className="line-card">
                    <h3>
                      {LINE_TYPE_TEXT[line.lineType]} <span className="muted">({line.context})</span>
                    </h3>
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
                ))}
              </ul>
            </section>
          ))}
        </>
      )}
    </DataGate>
  )
}
