import { DataGate } from '../components/DataGate'
import { formatCount } from '../format'

export function Method() {
  return (
    <DataGate>
      {({ ledger, coverage, source }) => (
        <article className="method">
          <h1>How the ledger was built</h1>
          <p>
            Each line type was tested on every match after the first 20% of the data. The forecast for a team uses
            only that team&apos;s earlier games, pulled toward the league rate with a pseudo-count of 2. It was
            scored against the plain league rate with the Brier score. The interval is a 95% bootstrap over matches.
          </p>
          <p>
            The test and its pass rule were written down and committed before any result was computed. Nothing was
            tuned after.
          </p>
          <p>
            What this doesn&apos;t test: utility setups, Operator hold spots, individual players, and smarter ways
            of weighting recent games. A line type failing here means this version of it didn&apos;t beat the
            league rate, not that scouting is useless.
          </p>
          <p>
            Data: the official GRID VALORANT data for the Sky&apos;s The Limit hackathon. This app only contains
            aggregate results. No raw match data is in the app or the repo.
          </p>
          <section className="method-file" aria-labelledby="loaded-file-heading">
            <h2 id="loaded-file-heading">Loaded aggregates file</h2>
            <p className="muted">
              {source.label}. {source.note}
            </p>
            <p className="muted">
              {formatCount(ledger.rows.length)} line types, {formatCount(coverage.seriesTotal)} series in coverage.
            </p>
          </section>
        </article>
      )}
    </DataGate>
  )
}
