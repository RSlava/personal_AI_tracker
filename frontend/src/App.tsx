import { Routes, Route } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import { BoardList } from './pages/BoardList'
import { BoardView } from './pages/BoardView'
import { Login } from './pages/Login'
import { ProtectedRoute } from './components/ProtectedRoute'

function Header() {
  const { user, isAuthenticated, logout } = useAuth()
  return (
    <div style={{ padding: '12px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #e0e0e0', background: '#fff' }}>
      <h2 style={{ margin: 0, fontWeight: 500, fontSize: 18 }}>Kanban Board</h2>
      {isAuthenticated && (
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <span style={{ fontSize: 13, color: '#666' }}>{user?.username}</span>
          <button onClick={logout} style={{ background: 'none', border: 'none', color: '#e53935', cursor: 'pointer', fontSize: 13 }}>Logout</button>
        </div>
      )}
    </div>
  )
}

function App() {
  return (
    <AuthProvider>
      <div style={{ minHeight: '100vh', background: '#f5f5f5' }}>
        <Header />
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><BoardList /></ProtectedRoute>} />
          <Route path="/board/:id" element={<ProtectedRoute><BoardView /></ProtectedRoute>} />
        </Routes>
      </div>
    </AuthProvider>
  )
}

export default App
