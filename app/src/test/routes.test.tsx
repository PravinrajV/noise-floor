import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import fixture from '../../../data/fixtures/sample.synthetic.json'
import { App } from '../App'
import { DataContext, type DataState } from '../data/context'
import { parseAggregates } from '../data/load'

function renderAt(path: string, state: DataState = parseAggregates(fixture)) {
  return render(
    <DataContext.Provider value={state}>
      <MemoryRouter initialEntries={[path]}>
        <App />
      </MemoryRouter>
    </DataContext.Provider>,
  )
}

describe('routes', () => {
  it('renders the ledger', () => {
    renderAt('/')
    expect(screen.getByRole('heading', { level: 1, name: 'Ledger' })).toBeInTheDocument()
    expect(screen.getAllByRole('row')).toHaveLength(6)
    expect(screen.getByText(/20 of 28 series have at least 6 scorable lines/)).toBeInTheDocument()
    expect(screen.getByText(/median is 6.0 scorable lines per series/)).toBeInTheDocument()
    expect(screen.getByText('Synthetic data, not real results')).toBeInTheDocument()
  })

  it('renders the prep sheet with a collapsed thin-history list', () => {
    renderAt('/sheet')
    expect(screen.getByRole('heading', { level: 1, name: 'Prep sheet' })).toBeInTheDocument()
    expect(screen.getByText('Team Alpha vs Team Bravo')).toBeInTheDocument()
    expect(screen.getByText(/Not enough history/)).toBeInTheDocument()
    expect(screen.getByText('January 1, 2025 (UTC)')).toBeInTheDocument()
    expect(screen.getByText('Ascent, Bind, Haven')).toBeInTheDocument()
    expect(screen.getByText('Synthetic data, not real results')).toBeInTheDocument()
  })

  it('renders the review', () => {
    renderAt('/review')
    expect(screen.getByRole('heading', { level: 1, name: 'Review' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Share consistent' })).toBeInTheDocument()
    expect(screen.getByText('Synthetic data, not real results')).toBeInTheDocument()
  })

  it('renders the scrim to-do', () => {
    renderAt('/todo')
    expect(screen.getByRole('heading', { level: 1, name: 'Scrim to-do' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Print' })).toBeInTheDocument()
    expect(screen.getByText('Synthetic data, not real results')).toBeInTheDocument()
  })

  it('shows an error state and no banner for a malformed file', () => {
    renderAt('/', parseAggregates({}))
    expect(screen.getByRole('alert')).toHaveTextContent('malformed')
    expect(screen.queryByText('Synthetic data, not real results')).not.toBeInTheDocument()
  })

  it('lists a map with no lines and says so', () => {
    const copy = structuredClone(fixture) as typeof fixture
    copy.example.maps.push('Split')
    renderAt('/sheet', parseAggregates(copy))
    expect(screen.getByRole('heading', { level: 2, name: 'Split' })).toBeInTheDocument()
    expect(screen.getByText('No earlier games on this map in the data.')).toBeInTheDocument()
    expect(screen.getByText('Ascent, Bind, Haven, Split')).toBeInTheDocument()
  })

  it('shows review rows with no tested lines without numbers', () => {
    const copy = structuredClone(fixture) as typeof fixture
    Object.assign(copy.review.rows[0], {
      testedLines: 0, consistentSheet: 0, consistentLeague: 0, shareSheet: 0, shareLeague: 0, diff: 0, ciLow: 0, ciHigh: 0,
    })
    renderAt('/review', parseAggregates(copy))
    const row = screen.getByRole('row', { name: /Pistol round site/ })
    expect(row).toHaveTextContent('No tested lines')
    expect(row).not.toHaveTextContent(/%|0\.000/)
  })
})
