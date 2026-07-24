import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { boardsApi, Board } from '../api/endpoints'

export function BoardList() {
  const [boards, setBoards] = useState<Board[]>([]);
  const [title, setTitle] = useState('');
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    boardsApi.list().then(res => setBoards(res.data)).catch(() => setError('Failed to load boards'));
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
  };

  return (
    <div style={{ padding: 24, maxWidth: 800, margin: '0 auto' }}>
      <div style={{ display: 'flex', gap: 8, marginBottom: 24 }}>
        <input
          placeholder="New board title"
          value={title}
          onChange={e => setTitle(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && createBoard()}
          style={{ flex: 1, padding: '10px 12px', border: '1px solid var(--border)', borderRadius: 4, fontSize: 14, background: 'var(--bg-input)', color: 'var(--text)' }}
        />
        <button onClick={createBoard} style={btnStyle}>Create Board</button>
      </div>

      {error && <p style={{ color: 'var(--danger)', fontSize: 13, marginBottom: 12 }}>{error}</p>}

      {boards.length === 0 && !error && <p style={{ color: 'var(--text-muted)' }}>No boards yet. Create one above.</p>}

      {boards.map(board => (
        <div
          key={board.id}
          onClick={() => navigate(`/board/${board.id}`)}
          style={{
            padding: '16px 20px',
            background: 'var(--bg-card)',
            borderRadius: 6,
            marginBottom: 8,
            cursor: 'pointer',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            border: '1px solid var(--border-light)',
          }}
        >
          <span style={{ fontSize: 16 }}>{board.title}</span>
          <button onClick={e => deleteBoard(board.id, e)} style={{ ...smallBtn, color: 'var(--danger)' }}>Delete</button>
        </div>
      ))}
    </div>
  );
}

const btnStyle: React.CSSProperties = {
  background: 'var(--primary)',
  color: 'var(--primary-text)',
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
