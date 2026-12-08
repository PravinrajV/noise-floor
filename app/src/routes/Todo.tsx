import { DataGate } from '../components/DataGate'
import { LabelBadge } from '../components/GradeBadge'
import { SimulatedChoicesBanner } from '../components/SimulatedChoicesBanner'
import { useChoices } from '../data/choicesContext'
import { LINE_TYPE_TEXT, groupByMap, lineKey } from '../format'

export function Todo() {
  const { choices } = useChoices()

  return (
    <DataGate>
      {({ example }) => {
        const keptOpen = example.lines.filter(
          (l) => choices[lineKey(l)] !== 'drop' && l.labelSheet !== 'consistent',
        )
        const dropped = example.lines.filter((l) => choices[lineKey(l)] === 'drop')

        return (
          <div className="todo">
            <h1>Scrim to-do</h1>
            <SimulatedChoicesBanner />
            <p className="lede">
              {example.teamPreparing} vs {example.teamScouted}: kept lines whose sheet label is inconsistent or not
              tested, grouped by map.
            </p>
            {keptOpen.length === 0 && <p>Nothing to practise.</p>}
            {groupByMap(keptOpen, example.maps).map(([map, lines]) => (
              <section key={map} aria-labelledby={`todo-map-${map}`} className="map-group">
                <h2 id={`todo-map-${map}`}>{map}</h2>
                <ul className="todo-list">
                  {lines.map((line) => {
                    const key = lineKey(line)
                    return (
                      <li key={key}>
                        <label className="todo-item">
                          <input type="checkbox" />
                          <span>
                            {LINE_TYPE_TEXT[line.lineType]} <span className="muted">({line.context})</span>
                          </span>{' '}
                          <LabelBadge label={line.labelSheet} />
                        </label>
                      </li>
                    )
                  })}
                </ul>
              </section>
            ))}
            <section aria-labelledby="todo-dropped" className="dropped-section">
              <h2 id="todo-dropped">Dropped lines</h2>
              {dropped.length === 0 ? (
                <p className="muted">No lines dropped.</p>
              ) : (
                <ul className="todo-list dropped-list">
                  {dropped.map((line) => (
                    <li key={lineKey(line)} className="muted">
                      <span>
                        {line.map}: {LINE_TYPE_TEXT[line.lineType]} ({line.context})
                      </span>{' '}
                      <LabelBadge label={line.labelSheet} />
                    </li>
                  ))}
                </ul>
              )}
            </section>
            <button type="button" className="print-button" onClick={() => window.print()}>
              Print
            </button>
          </div>
        )
      }}
    </DataGate>
  )
}
