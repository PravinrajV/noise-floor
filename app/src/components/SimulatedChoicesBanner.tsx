import { useChoices } from '../data/choicesContext'

export function SimulatedChoicesBanner() {
  const { hasChoices, isDemo, resetChoices } = useChoices()
  if (isDemo) {
    return (
      <div className="simulated-banner" role="note">
        <span>Coach choices on this page are simulated for the demo. No coach made them.</span>
        <button type="button" className="reset-button" onClick={resetChoices}>
          Reset choices
        </button>
      </div>
    )
  }
  if (!hasChoices) return null
  return (
    <div className="choices-bar" role="note">
      <span>Your keep and drop choices are saved in this browser only.</span>
      <button type="button" className="reset-button" onClick={resetChoices}>
        Reset choices
      </button>
    </div>
  )
}
