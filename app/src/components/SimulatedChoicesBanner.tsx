import { useChoices } from '../data/choicesContext'

export function SimulatedChoicesBanner() {
  const { hasChoices, resetChoices } = useChoices()
  if (!hasChoices) return null

  return (
    <div className="simulated-banner" role="note">
      <span>Coach choices on this page are simulated for the demo. No coach made them.</span>
      <button type="button" className="reset-button" onClick={resetChoices}>
        Reset choices
      </button>
    </div>
  )
}
