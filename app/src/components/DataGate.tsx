import type { ReactNode } from 'react'
import { useDataState } from '../data/context'
import type { Aggregates } from '../data/types'

export function DataGate({ children }: { children: (data: Aggregates) => ReactNode }) {
  const state = useDataState()
  if (state.status === 'loading') {
    return (
      <p role="status" className="muted">
        Loading data…
      </p>
    )
  }
  if (state.status === 'error') {
    return (
      <div role="alert" className="error-state">
        <h2>Cannot show this data</h2>
        <p>{state.message}</p>
        <ul>
          {state.problems.slice(0, 8).map((p) => (
            <li key={p}>
              <code>{p}</code>
            </li>
          ))}
        </ul>
        {state.problems.length > 8 && <p>and {state.problems.length - 8} more problems.</p>}
      </div>
    )
  }
  return <>{children(state.data)}</>
}
