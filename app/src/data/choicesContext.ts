import { createContext, useContext } from 'react'
import type { ExampleLine } from './types'
import { lineKey } from '../format'

export type Choice = 'keep' | 'drop'
export type ChoicesMap = Record<string, Choice>

export interface ChoicesContextValue {
  choices: ChoicesMap
  hasChoices: boolean
  isDemo: boolean
  setChoice: (key: string, choice: Choice) => void
  resetChoices: () => void
}

const noop = () => {}

export const ChoicesContext = createContext<ChoicesContextValue>({
  choices: {},
  hasChoices: false,
  isDemo: false,
  setChoice: noop,
  resetChoices: noop,
})

export function useChoices(): ChoicesContextValue {
  return useContext(ChoicesContext)
}

export function buildDemoChoices(lines: ExampleLine[]): ChoicesMap {
  const result: ChoicesMap = {}
  for (const line of lines) {
    result[lineKey(line)] = line.grade !== 'worse_than_league' ? 'keep' : 'drop'
  }
  return result
}

export function storageKeyForMatch(matchLabel: string, date: string): string {
  return `noise-floor:choices:${matchLabel}:${date}`
}
