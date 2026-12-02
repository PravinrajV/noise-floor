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
    expect(screen.getByText(/20 of 28 series/)).toBeInTheDocument()
    expect(screen.getByText('Synthetic data, not real results')).toBeInTheDocument()
  })

  it('renders the prep sheet with a collapsed thin-history list', () => {
    renderAt('/sheet')
    expect(screen.getByRole('heading', { level: 1, name: 'Prep sheet' })).toBeInTheDocument()
    expect(screen.getByText('Team Alpha vs Team Bravo')).toBeInTheDocument()
    expect(screen.getByText(/Not enough history/)).toBeInTheDocument()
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
})
