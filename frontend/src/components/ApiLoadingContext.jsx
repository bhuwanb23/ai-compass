import { createContext, useContext } from 'react'

export const ApiLoadingContext = createContext(false)

export function useApiLoading() {
  return useContext(ApiLoadingContext)
}
