import { Routes, Route } from 'react-router-dom'
import { BoardList } from './pages/BoardList'
import { BoardView } from './pages/BoardView'

function App() {
  return (
    <div style={{ minHeight: '100vh', background: '#f5f5f5' }}>
      <div style={{ padding: '12px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #e0e0e0', background: '#fff' }}>
        <h2 style={{ margin: 0, fontWeight: 500, fontSize: 18 }}>Kanban Board</h2>
      </div>
      <Routes>
        <Route path="/" element={<BoardList />} />
        <Route path="/board/:id" element={<BoardView />} />
      </Routes>
    </div>
  )
}

export default App
