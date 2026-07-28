import { useState, useEffect, useRef } from 'react'

interface SearchBarProps {
  onSearch: (query: string) => void
  placeholder?: string
}

export function SearchBar({ onSearch, placeholder = 'Search cards...' }: SearchBarProps) {
  const [value, setValue] = useState('')
  const timer = useRef<ReturnType<typeof setTimeout>>()

  useEffect(() => {
    clearTimeout(timer.current)
    timer.current = setTimeout(() => onSearch(value), 300)
    return () => clearTimeout(timer.current)
  }, [value])

  return (
    <input
      placeholder={placeholder}
      value={value}
      onChange={e => setValue(e.target.value)}
      style={{ flex: 1, padding: '8px 12px', border: '1px solid var(--border)', borderRadius: 4, fontSize: 14, background: 'var(--bg-input)', color: 'var(--text)' }}
    />
  )
}
