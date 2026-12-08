import { useCallback, useEffect, useState, type ReactNode } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import {
  ChoicesContext,
  buildDemoChoices,
  storageKeyForMatch,
  type Choice,
  type ChoicesMap,
} from './choicesContext'
import { useDataState } from './context'
import type { ExampleLine } from './types'

function readStoredChoices(storageKey: string): ChoicesMap {
  try {
    const raw = window.localStorage.getItem(storageKey)
    if (!raw) return {}
    const parsed: unknown = JSON.parse(raw)
    if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) return {}
    const clean: ChoicesMap = {}
    for (const [k, v] of Object.entries(parsed as Record<string, unknown>)) {
      if (v === 'keep' || v === 'drop') clean[k] = v
    }
    return clean
  } catch {
    return {}
  }
}

function writeStoredChoices(storageKey: string, map: ChoicesMap) {
  try {
    if (Object.keys(map).length === 0) {
      window.localStorage.removeItem(storageKey)
    } else {
      window.localStorage.setItem(storageKey, JSON.stringify(map))
    }
  } catch {
    // Ignore storage errors in restricted environments.
  }
}

function MatchChoicesProvider({
  storageKey,
  lines,
  isDemo,
  children,
}: {
  storageKey: string
  lines: ExampleLine[]
  isDemo: boolean
  children: ReactNode
}) {
  const location = useLocation()
  const navigate = useNavigate()

  const [choices, setChoices] = useState<ChoicesMap>(() =>
    isDemo ? buildDemoChoices(lines) : readStoredChoices(storageKey),
  )

  // Demo choices are simulated and live in memory only, so they never show up later as
  // if a visitor had made them.
  useEffect(() => {
    if (!isDemo) writeStoredChoices(storageKey, choices)
  }, [storageKey, choices, isDemo])

  const setChoice = useCallback((key: string, choice: Choice) => {
    setChoices((prev) => ({ ...prev, [key]: choice }))
  }, [])

  const resetChoices = useCallback(() => {
    if (!isDemo) writeStoredChoices(storageKey, {})
    setChoices({})
    const params = new URLSearchParams(location.search)
    if (params.has('demo')) {
      params.delete('demo')
      const nextSearch = params.toString()
      navigate(
        { pathname: location.pathname, search: nextSearch ? `?${nextSearch}` : '' },
        { replace: true },
      )
    }
  }, [storageKey, isDemo, location.pathname, location.search, navigate])

  const hasChoices = Object.keys(choices).length > 0

  return (
    <ChoicesContext.Provider value={{ choices, hasChoices, isDemo, setChoice, resetChoices }}>
      {children}
    </ChoicesContext.Provider>
  )
}

export function ChoicesProvider({ children }: { children: ReactNode }) {
  const dataState = useDataState()
  const location = useLocation()
  const isDemo = new URLSearchParams(location.search).get('demo') === '1'

  if (dataState.status !== 'ready') {
    return <>{children}</>
  }

  const { example } = dataState.data
  const storageKey = storageKeyForMatch(example.matchLabel, example.date)

  return (
    <MatchChoicesProvider
      key={`${storageKey}:${isDemo ? 'demo' : 'normal'}`}
      storageKey={storageKey}
      lines={example.lines}
      isDemo={isDemo}
    >
      {children}
    </MatchChoicesProvider>
  )
}
