import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { boardsApi, Board } from '../api/endpoints'
import { ConfirmDialog } from '../components/ConfirmDialog'
import { LoadingSpinner } from '../components/LoadingSpinner'

export function BoardList() {
  const [boards, setBoards] = useState<Board[]>([]);
  const [title, setTitle] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [deleteId, setDeleteId] = useState<number | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    boardsApi.list().then(res => { setBoards(res.data); setLoading(false); }).catch(() => { setError('Failed to load boards'); setLoading(false); });
  }, []);

  const createBoard = async () => {
    if (!title.trim()) return;
    try {
      const res = await boardsApi.create({ title });
      setBoards(prev => [...prev, res.data]);
      setTitle('');
      setError('');
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message || 'Failed to create board');
    }
  };

  const deleteBoard = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation();
    await boardsApi.delete(id);
    setBoards(prev => prev.filter(b => b.id !== id));
    setDeleteId(null);
  };

  if (loading) return <LoadingSpinner message="Loading boards..." />;

  return (
    <div style={{ padding: 24, maxWidth: 800, margin: '0 auto' }}>
      <div style={{ display: 'flex', gap: 8, marginBottom: 24 }}>
        <input
          placeholder="New board title"
          value={title}
          onChange={e => setTitle(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && createBoard()}
          style={{ flex: 1, padding: '10px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14 }}
        />
        <button onClick={createBoard} style={btnStyle}>Create Board</button>
      </div>

      {error && <p style={{ color: 'red', fontSize: 13, marginBottom: 12 }}>{error}</p>}

      {boards.length === 0 && !error && <p style={{ color: '#888' }}>No boards yet. Create one above.</p>}

      {boards.map(board => (
        <div
          key={board.id}
          onClick={() => navigate(`/board/${board.id}`)}
          style={{
            padding: '16px 20px',
            background: '#fff',
            borderRadius: 6,
            marginBottom: 8,
            cursor: 'pointer',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            border: '1px solid #eee',
          }}
        >
          <div>
            <span style={{ fontSize: 16 }}>{board.title}</span>
            {board.description && <p style={{ margin: '4px 0 0', fontSize: 12, color: '#888' }}>{board.description}</p>}
          </div>
          <button onClick={e => setDeleteId(board.id)} style={{ ...smallBtn, color: '#e53935' }}>Delete</button>
        </div>
      ))}

      <ConfirmDialog
        open={deleteId !== null}
        title="Delete Board"
        message="Are you sure you want to delete this board? All columns and cards will be permanently removed."
        onConfirm={() => deleteId && deleteBoard(deleteId, {} as React.MouseEvent)}
        onCancel={() => setDeleteId(null)}
      />
    </div>
  );
}

const btnStyle: React.CSSProperties = {
  background: '#1976d2',
  color: '#fff',
  border: 'none',
  borderRadius: 4,
  padding: '10px 20px',
  cursor: 'pointer',
  fontSize: 14,
};

const smallBtn: React.CSSProperties = {
  background: 'none',
  border: 'none',
  cursor: 'pointer',
  fontSize: 13,
};
