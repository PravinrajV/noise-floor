import { BssBar } from '../components/BssBar'
import { DataGate } from '../components/DataGate'
import { Definitions } from '../components/Definitions'
import { GradeBadge } from '../components/GradeBadge'
import { LINE_TYPE_TEXT, formatCount, signed } from '../format'

export function Ledger() {
  return (
    <DataGate>
      {({ ledger, coverage, source }) => {
        const extent =
          Math.max(0.01, ...ledger.rows.flatMap((r) => [Math.abs(r.ciLow), Math.abs(r.ciHigh), Math.abs(r.bss)])) * 1.1
        return (
          <>
            <h1>Ledger</h1>
            <p className="lede">
              Each row is a common kind of scouting line. The score asks one thing: did a team&apos;s own history
              forecast its next match better than the league-wide rate? Right of zero means better. Left of zero
              means worse.
            </p>
            <div className="table-scroll" tabIndex={0} role="region" aria-label="Ledger table, scrollable">
              <table className="ledger">
                <caption className="sr-only">Skill score against the league guess, by line type</caption>
                <thead>
                  <tr>
                    <th scope="col">Line</th>
                    <th scope="col">BSS and interval</th>
                    <th scope="col" className="num">Evaluations</th>
                    <th scope="col" className="num">Series</th>
                    <th scope="col">Grade</th>
                  </tr>
                </thead>
                <tbody>
                  {ledger.rows.map((row) => (
                    <tr key={row.lineType}>
                      <th scope="row">{LINE_TYPE_TEXT[row.lineType]}</th>
                      <td>
                        <div className="bss-cell">
                          <BssBar bss={row.bss} ciLow={row.ciLow} ciHigh={row.ciHigh} extent={extent} />
                          <span className="bss-text">
                            {signed(row.bss)}{' '}
                            <span className="muted">
                              ({signed(row.ciLow)} to {signed(row.ciHigh)})
                            </span>
                          </span>
                        </div>
                      </td>
                      <td className="num">{formatCount(row.evaluations)}</td>
                      <td className="num">{formatCount(row.series)}</td>
                      <td>
                        <GradeBadge grade={row.grade} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <section className="coverage" aria-labelledby="coverage-heading">
              <h2 id="coverage-heading">Coverage</h2>
              <p>
                {coverage.seriesWithEnough} of {coverage.seriesTotal} Cloud9 matches had at least{' '}
                {coverage.threshold} lines on the opponent with enough history to score (median {coverage.median}).
              </p>
              <p className="muted">
                {source.label}. {source.note}
              </p>
            </section>
            <Definitions />
          </>
        )
      }}
    </DataGate>
  )
}
