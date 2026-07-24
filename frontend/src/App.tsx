import { Routes, Route } from 'react-router-dom'
import { useTheme } from './theme'
import { BoardList } from './pages/BoardList'
import { BoardView } from './pages/BoardView'

function App() {
  const { theme, colors, toggleTheme } = useTheme()

  return (
    <div style={{ minHeight: '100vh', background: colors.bgPrimary, color: colors.textPrimary, transition: 'background 0.2s, color 0.2s' }}>
      <div style={{ padding: '12px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: `1px solid ${colors.border}`, background: colors.bgSecondary }}>
        <h2 style={{ margin: 0, fontWeight: 500, fontSize: 18 }}>Kanban Board</h2>
        <button
          onClick={toggleTheme}
          style={{
            border: `1px solid ${colors.border}`,
            borderRadius: 4,
            padding: '6px 12px',
            cursor: 'pointer',
            fontSize: 13,
            color: colors.textSecondary,
            background: colors.bgTertiary,
          }}
        >
          {theme === 'light' ? '🌙 Dark' : '☀️ Light'}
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
