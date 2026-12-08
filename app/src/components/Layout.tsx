import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { useDataState } from '../data/context'

const NAV = [
  { to: '/', label: 'Ledger', end: true, carryDemo: false },
  { to: '/sheet', label: 'Prep sheet', end: false, carryDemo: true },
  { to: '/review', label: 'Review', end: false, carryDemo: true },
  { to: '/todo', label: 'Scrim to-do', end: false, carryDemo: true },
  { to: '/method', label: 'Method', end: false, carryDemo: false },
]

export function Layout() {
  const state = useDataState()
  const location = useLocation()
  const synthetic = state.status === 'ready' && state.data.synthetic
  const isDemo = new URLSearchParams(location.search).get('demo') === '1'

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
                <NavLink to={item.carryDemo && isDemo ? `${item.to}?demo=1` : item.to} end={item.end}>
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
      <footer className="site-footer">
        Noise Floor, by Pravinraj Vincent, independent developer.
      </footer>
    </>
  )
}
