import { DataGate } from '../components/DataGate'
import { LabelBadge } from '../components/GradeBadge'
import { LINE_TYPE_TEXT, groupByMap } from '../format'

export function Todo() {
  return (
    <DataGate>
      {({ example }) => {
        const open = example.lines.filter((l) => l.labelSheet !== 'consistent')
        return (
          <div className="todo">
            <h1>Scrim to-do</h1>
            <p className="lede">
              Placeholder list. {example.teamPreparing} vs {example.teamScouted}: lines whose sheet label is
              inconsistent or not tested, grouped by map.
            </p>
            {open.length === 0 && <p>Nothing to practise.</p>}
            {groupByMap(open, example.maps).map(([map, lines]) => (
              <section key={map} aria-labelledby={`todo-map-${map}`} className="map-group">
                <h2 id={`todo-map-${map}`}>{map}</h2>
                <ul className="todo-list">
                  {lines.map((line) => (
                    <li key={`${line.map}-${line.lineType}-${line.context}`}>
                      <span className="box" aria-hidden="true" />
                      <span>
                        {LINE_TYPE_TEXT[line.lineType]} <span className="muted">({line.context})</span>
                      </span>{' '}
                      <LabelBadge label={line.labelSheet} />
                    </li>
                  ))}
                </ul>
              </section>
            ))}
            <button type="button" className="print-button" onClick={() => window.print()}>
              Print
            </button>
          </div>
        )
      }}
    </DataGate>
  )
}
