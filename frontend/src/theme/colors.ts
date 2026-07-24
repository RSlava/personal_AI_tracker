export interface ThemeColors {
  bgPrimary: string
  bgSecondary: string
  bgTertiary: string
  bgCard: string
  bgInput: string
  bgHover: string
  textPrimary: string
  textSecondary: string
  textMuted: string
  border: string
  borderLight: string
  accent: string
  accentHover: string
  danger: string
  shadow: string
}

export const lightColors: ThemeColors = {
  bgPrimary: '#f5f5f5',
  bgSecondary: '#ffffff',
  bgTertiary: '#ebecf0',
  bgCard: '#ffffff',
  bgInput: '#ffffff',
  bgHover: '#f0f0f0',
  textPrimary: '#333333',
  textSecondary: '#555555',
  textMuted: '#888888',
  border: '#e0e0e0',
  borderLight: '#eeeeee',
  accent: '#1976d2',
  accentHover: '#1565c0',
  danger: '#e53935',
  shadow: 'rgba(0,0,0,0.06)',
}

export const darkColors: ThemeColors = {
  bgPrimary: '#121212',
  bgSecondary: '#1e1e1e',
  bgTertiary: '#2d2d2d',
  bgCard: '#252525',
  bgInput: '#2d2d2d',
  bgHover: '#383838',
  textPrimary: '#e0e0e0',
  textSecondary: '#b0b0b0',
  textMuted: '#808080',
  border: '#404040',
  borderLight: '#333333',
  accent: '#42a5f5',
  accentHover: '#64b5f6',
  danger: '#ef5350',
  shadow: 'rgba(0,0,0,0.3)',
}
