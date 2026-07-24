import { Routes, Route } from 'react-router-dom'
import { useTheme } from './ThemeContext'
import { BoardList } from './pages/BoardList'
import { BoardView } from './pages/BoardView'

function App() {
  const { theme, toggleTheme } = useTheme()

  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg)', color: 'var(--text)', transition: 'background 0.2s, color 0.2s' }}>
      <div style={{ padding: '12px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-header)', background: 'var(--bg-header)' }}>
        <h2 style={{ margin: 0, fontWeight: 500, fontSize: 18 }}>Kanban Board</h2>
        <button
          onClick={toggleTheme}
          style={{
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            fontSize: 20,
            padding: '4px 8px',
            borderRadius: 4,
            color: 'var(--text)',
          }}
          title={theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode'}
        >
          {theme === 'light' ? '🌙' : '☀️'}
        </button>
      </div>
      <Routes>
        <Route path="/" element={<BoardList />} />
        <Route path="/board/:id" element={<BoardView />} />
      </Routes>
    </div>
  )
}

export default App
