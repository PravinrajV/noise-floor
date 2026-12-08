import { DataGate } from '../components/DataGate'
import { GradeBadge } from '../components/GradeBadge'
import { ProbTable } from '../components/ProbTable'
import { SimulatedChoicesBanner } from '../components/SimulatedChoicesBanner'
import { useChoices } from '../data/choicesContext'
import type { ExampleLine } from '../data/types'
import { LINE_TYPE_TEXT, formatDate, groupByLineType, historyText, lineKey, mapsWithLines } from '../format'

export const MIN_HISTORY = 3

function LineCard({ line }: { line: ExampleLine }) {
  const { choices, setChoice } = useChoices()
  const key = lineKey(line)
  const choice = choices[key]
  const label = `${LINE_TYPE_TEXT[line.lineType]} (${line.context}) on ${line.map}`

  return (
    <li className={`line-card${choice === 'drop' ? ' line-card-dropped' : ''}`}>
      <div className="line-head">
        <h4>
          {LINE_TYPE_TEXT[line.lineType]} <span className="muted">({line.context})</span>
        </h4>
        <GradeBadge grade={line.grade} />
      </div>
      <p className="classes">Classes: {line.classes.join(', ')}</p>
      <ProbTable line={line} />
      <p>
        Sheet pick <strong>{line.sheetPick}</strong>, seen <strong>{historyText(line)}</strong> times before.
      </p>
      <div className="choice-group" role="group" aria-label={`Coach choice for ${label}`}>
        <button
          type="button"
          className="choice-button"
          aria-pressed={choice === 'keep'}
          onClick={() => setChoice(key, 'keep')}
        >
          Keep
        </button>
        <button
          type="button"
          className="choice-button"
          aria-pressed={choice === 'drop'}
          onClick={() => setChoice(key, 'drop')}
        >
          Drop
        </button>
      </div>
    </li>
  )
}

export function Sheet() {
  return (
    <DataGate>
      {({ example }) => {
        const thin = example.lines.filter((l) => l.history.n < MIN_HISTORY)
        return (
          <>
            <h1>Prep sheet</h1>
            <SimulatedChoicesBanner />
            <section aria-label="Match" className="sheet-header">
              <p className="match-label">{example.matchLabel}</p>
              <dl className="meta">
                <div>
                  <dt>Date</dt>
                  <dd>{formatDate(example.date)}</dd>
                </div>
                <div>
                  <dt>Tournament</dt>
                  <dd>{example.tournament}</dd>
                </div>
                <div>
                  <dt>Team scouted</dt>
                  <dd>{example.teamScouted}</dd>
                </div>
                <div>
                  <dt>Maps</dt>
                  <dd>{example.maps.join(', ')}</dd>
                </div>
              </dl>
            </section>
            {mapsWithLines(example.lines, example.maps).map(([map, mapLines]) => {
              const shown = mapLines.filter((l) => l.history.n >= MIN_HISTORY)
              return (
                <section key={map} aria-labelledby={`map-${map}`} className="map-group">
                  <h2 id={`map-${map}`}>{map}</h2>
                  {mapLines.length === 0 && (
                    <p className="muted">
                      No earlier games on {map} for {example.teamScouted} in the data, so the sheet has nothing to
                      say here.
                    </p>
                  )}
                  {mapLines.length > 0 && shown.length === 0 && (
                    <p className="muted">Every line on this map is in the Not enough history list below.</p>
                  )}
                  {groupByLineType(shown).map(([type, group]) => (
                    <section key={type} aria-label={`${map}: ${LINE_TYPE_TEXT[type]}`}>
                      <h3>{LINE_TYPE_TEXT[type]}</h3>
                      <ul className="line-list">
                        {group.map((line) => (
                          <LineCard key={lineKey(line)} line={line} />
                        ))}
                      </ul>
                    </section>
                  ))}
                </section>
              )
            })}
            <details className="thin-history">
              <summary>Not enough history ({thin.length})</summary>
              {thin.length === 0 ? (
                <p>Every line has enough prior observations.</p>
              ) : (
                <ul>
                  {thin.map((line) => (
                    <li key={lineKey(line)}>
                      {line.map}: {LINE_TYPE_TEXT[line.lineType]} ({line.context}), {line.history.n} prior
                      observations
                    </li>
                  ))}
                </ul>
              )}
            </details>
          </>
        )
      }}
    </DataGate>
  )
}
