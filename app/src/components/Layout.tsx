import { NavLink, Outlet } from 'react-router-dom'
import { useDataState } from '../data/context'

const NAV = [
  { to: '/', label: 'Ledger', end: true },
  { to: '/sheet', label: 'Prep sheet', end: false },
  { to: '/review', label: 'Review', end: false },
  { to: '/todo', label: 'Scrim to-do', end: false },
]

export function Layout() {
  const state = useDataState()
  const synthetic = state.status === 'ready' && state.data.synthetic
  return (
    <>
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      {synthetic && (
        <div className="synthetic-banner" role="note">
          Synthetic data, not real results
        </div>
      )}
      <header className="site-header">
        <p className="brand">Noise Floor</p>
        <nav aria-label="Main">
          <ul className="nav-list">
            {NAV.map((item) => (
              <li key={item.to}>
                <NavLink to={item.to} end={item.end}>
                  {item.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
      </header>
      <main id="main" tabIndex={-1}>
        <Outlet />
      </main>
    </>
  )
}
