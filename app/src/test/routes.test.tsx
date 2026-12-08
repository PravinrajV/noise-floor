import { fireEvent, render, screen, within } from '@testing-library/react'
import axe from 'axe-core'
import { MemoryRouter } from 'react-router-dom'
import rawFixture from '@aggregates'
import { App } from '../App'
import { DataContext, type DataState } from '../data/context'
import { parseAggregates } from '../data/load'
import type { Aggregates } from '../data/types'

const fixture = rawFixture as Aggregates

function renderAt(path: string, state: DataState = parseAggregates(fixture)) {
  return render(
    <DataContext.Provider value={state}>
      <MemoryRouter initialEntries={[path]}>
        <App />
      </MemoryRouter>
    </DataContext.Provider>,
  )
}

beforeEach(() => {
  window.localStorage.clear()
})

describe('routes', () => {
  it('renders the ledger with updated copy, operator label and footer', () => {
    renderAt('/')
    expect(screen.getByRole('heading', { level: 1, name: 'Ledger' })).toBeInTheDocument()
    expect(screen.getAllByRole('row')).toHaveLength(6)
    expect(
      screen.getByText(/did a team's own history forecast its next match better than the league-wide rate/i),
    ).toBeInTheDocument()
    expect(
      screen.getByText(
        /20 of 28 Cloud9 matches had at least 6 lines on the opponent with enough history to score \(median 6\)\./,
      ),
    ).toBeInTheDocument()
    expect(screen.getByRole('row', { name: /Operator on the team/ })).toBeInTheDocument()
    expect(screen.queryByText('Operator holder')).not.toBeInTheDocument()
    expect(screen.getByText('Synthetic data, not real results')).toBeInTheDocument()
    expect(screen.getByText('Noise Floor, by Pravinraj Vincent, independent developer.')).toBeInTheDocument()
  })

  it('renders the prep sheet with UTC date, maps and keep/drop controls', () => {
    renderAt('/sheet')
    expect(screen.getByRole('heading', { level: 1, name: 'Prep sheet' })).toBeInTheDocument()
    expect(screen.getByText('Team Alpha vs Team Bravo')).toBeInTheDocument()
    expect(screen.getByText('January 1, 2025 (UTC)')).toBeInTheDocument()
    expect(screen.getByText('Ascent, Bind, Haven')).toBeInTheDocument()
    expect(screen.getByText(/Not enough history/)).toBeInTheDocument()
    expect(screen.queryByText(/Coach choices on this page are simulated/)).not.toBeInTheDocument()

    const keepButtons = screen.getAllByRole('button', { name: 'Keep' })
    expect(keepButtons.length).toBeGreaterThan(0)
    fireEvent.click(keepButtons[0])
    expect(keepButtons[0]).toHaveAttribute('aria-pressed', 'true')
    expect(screen.getByText('Your keep and drop choices are saved in this browser only.')).toBeInTheDocument()
    expect(screen.queryByText(/Coach choices on this page are simulated/)).not.toBeInTheDocument()
  })

  it('never stores demo choices, so a later plain visit has no choices or banner', () => {
    const first = renderAt('/sheet?demo=1')
    expect(screen.getByText(/Coach choices on this page are simulated/)).toBeInTheDocument()
    first.unmount()
    expect(Object.keys(window.localStorage).filter((k) => k.startsWith('noise-floor:choices:'))).toEqual([])
    renderAt('/sheet')
    expect(screen.queryByText(/Coach choices on this page are simulated/)).not.toBeInTheDocument()
    expect(screen.queryByText(/saved in this browser/)).not.toBeInTheDocument()
  })

  it('lists a map with no lines and shows the no-history note', () => {
    const copy = structuredClone(fixture)
    copy.example.maps.push('Split')
    renderAt('/sheet', parseAggregates(copy))
    expect(screen.getByRole('heading', { level: 2, name: 'Split' })).toBeInTheDocument()
    expect(
      screen.getByText(
        'No earlier games on Split for Team Bravo in the data, so the sheet has nothing to say here.',
      ),
    ).toBeInTheDocument()
    expect(screen.getByText('Ascent, Bind, Haven, Split')).toBeInTheDocument()
  })

  it('loads the demo preset from ?demo=1, shows banner, carries query on nav, and resets', () => {
    renderAt('/sheet?demo=1')
    expect(
      screen.getByText('Coach choices on this page are simulated for the demo. No coach made them.'),
    ).toBeInTheDocument()

    // Lines with worse_than_league are dropped; others are kept.
    const dropButtons = screen.getAllByRole('button', { name: 'Drop' })
    const keepButtons = screen.getAllByRole('button', { name: 'Keep' })
    expect(dropButtons.some((b) => b.getAttribute('aria-pressed') === 'true')).toBe(true)
    expect(keepButtons.some((b) => b.getAttribute('aria-pressed') === 'true')).toBe(true)

    // Nav links to review and todo carry ?demo=1.
    expect(screen.getByRole('link', { name: 'Review' })).toHaveAttribute('href', '/review?demo=1')
    expect(screen.getByRole('link', { name: 'Scrim to-do' })).toHaveAttribute('href', '/todo?demo=1')

    // Navigating to Review marks dropped lines and keeps their labels visible.
    fireEvent.click(screen.getByRole('link', { name: 'Review' }))
    expect(screen.getByRole('heading', { level: 1, name: 'Review' })).toBeInTheDocument()
    expect(screen.getAllByText('Dropped by coach (simulated)').length).toBeGreaterThan(0)

    // Reset clears choices and removes the banner.
    fireEvent.click(screen.getByRole('button', { name: 'Reset choices' }))
    expect(screen.queryByText(/Coach choices on this page are simulated/)).not.toBeInTheDocument()
    expect(screen.queryByText('Dropped by coach (simulated)')).not.toBeInTheDocument()
  })

  it('labels a visitor\'s own drop on Review without calling it simulated', () => {
    renderAt('/sheet')
    fireEvent.click(screen.getAllByRole('button', { name: 'Drop' })[0])
    fireEvent.click(screen.getByRole('link', { name: 'Review' }))
    expect(screen.getAllByText('Dropped by you')).toHaveLength(1)
    expect(screen.queryByText('Dropped by coach (simulated)')).not.toBeInTheDocument()
  })

  it('lists every map on Review, including one with no lines', () => {
    const copy = structuredClone(fixture)
    copy.example.maps = [...copy.example.maps, 'Split']
    renderAt('/review', parseAggregates(copy))
    expect(screen.getByRole('heading', { level: 2, name: 'Split' })).toBeInTheDocument()
    expect(
      screen.getByText(/The sheet had no lines on Split for .+, so there's nothing to review here\./),
    ).toBeInTheDocument()
  })

  it('renders review overall summary and 0-tested rows with footnote', () => {
    const copy = structuredClone(fixture)
    Object.assign(copy.review.rows[0], {
      testedLines: 0,
      consistentSheet: 0,
      consistentLeague: 0,
      shareSheet: 0,
      shareLeague: 0,
      diff: 0,
      ciLow: 0,
      ciHigh: 0,
    })
    renderAt('/review', parseAggregates(copy))
    expect(screen.getByRole('heading', { level: 1, name: 'Review' })).toBeInTheDocument()
    expect(
      screen.getByText(
        /Across 5,000 tested lines, the sheet's pick was the match's most common outcome 61.0% of the time\. A plain league-average guess managed 63.0%\./,
      ),
    ).toBeInTheDocument()
    const row = screen.getByRole('row', { name: /Pistol round site/ })
    expect(row).toHaveTextContent("Can't be tested from one match")
    expect(row).not.toHaveTextContent(/%|0\.000/)
    expect(
      screen.getByText(
        "These lines happen at most once per map in a match, so a single match can't confirm or contradict them.",
      ),
    ).toBeInTheDocument()
  })

  it('filters scrim to-do by kept lines and lists dropped lines at the end', () => {
    renderAt('/todo?demo=1')
    expect(screen.getByRole('heading', { level: 1, name: 'Scrim to-do' })).toBeInTheDocument()
    expect(
      screen.getByText('Coach choices on this page are simulated for the demo. No coach made them.'),
    ).toBeInTheDocument()

    // Kept lines that are inconsistent or not tested get checkboxes.
    const checkboxes = screen.getAllByRole('checkbox')
    expect(checkboxes.length).toBeGreaterThan(0)

    // Dropped lines section contains the worse_than_league lines.
    const droppedSection = screen.getByRole('heading', { level: 2, name: 'Dropped lines' }).closest('section')!
    expect(within(droppedSection).getAllByRole('listitem').length).toBeGreaterThan(0)
  })

  it('renders the Method page with the required copy', () => {
    renderAt('/method')
    expect(screen.getByRole('heading', { level: 1, name: 'How the ledger was built' })).toBeInTheDocument()
    expect(
      screen.getByText(/Each line type was tested on every match after the first 20% of the data/),
    ).toBeInTheDocument()
    expect(
      screen.getByText(/The test and its pass rule were written down and committed before any result was computed/),
    ).toBeInTheDocument()
    expect(screen.getByText(/What this doesn't test: utility setups, Operator hold spots/)).toBeInTheDocument()
    expect(
      screen.getByText(/Data: the official GRID VALORANT data for the Sky's The Limit hackathon/),
    ).toBeInTheDocument()
  })

  it('shows an error state and no banner for a malformed file', () => {
    renderAt('/', parseAggregates({}))
    expect(screen.getByRole('alert')).toHaveTextContent('malformed')
    expect(screen.queryByText('Synthetic data, not real results')).not.toBeInTheDocument()
  })
})

describe('accessibility', () => {
  for (const path of ['/', '/sheet', '/sheet?demo=1', '/review', '/todo', '/method']) {
    it(`has no axe violations on ${path}`, async () => {
      const { container } = renderAt(path)
      const results = await axe.run(container, {
        rules: {
          // jsdom does not compute layout/CSS colors reliably.
          'color-contrast': { enabled: false },
        },
      })
      expect(results.violations).toEqual([])
    })
  }
})
