import type { ExampleLine } from '../data/types'
import { pct } from '../format'

export function ProbTable({ line }: { line: ExampleLine }) {
  return (
    <table className="prob-table">
      <caption className="sr-only">
        Team rate against league rate for {line.classes.join(', ')}
      </caption>
      <thead>
        <tr>
          <th scope="col">Class</th>
          <th scope="col">Team</th>
          <th scope="col">League</th>
        </tr>
      </thead>
      <tbody>
        {line.classes.map((cls, i) => (
          <tr key={cls}>
            <th scope="row">{cls}</th>
            <td>{pct(line.teamProb[i])}</td>
            <td>{pct(line.leagueProb[i])}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
