import { createContext, useContext } from 'react'
import type { LoadResult } from './load'

export type DataState = { status: 'loading' } | LoadResult

export const DataContext = createContext<DataState>({ status: 'loading' })

export function useDataState(): DataState {
  return useContext(DataContext)
}
