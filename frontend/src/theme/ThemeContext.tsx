import { createContext, useContext } from 'react'
import { ThemeColors, lightColors } from './colors'

export type Theme = 'light' | 'dark'

export interface ThemeContextValue {
  theme: Theme
  colors: ThemeColors
  toggleTheme: () => void
}

export const ThemeContext = createContext<ThemeContextValue>({
  theme: 'light',
  colors: lightColors,
  toggleTheme: () => {},
})

export function useTheme(): ThemeContextValue {
  return useContext(ThemeContext)
}
