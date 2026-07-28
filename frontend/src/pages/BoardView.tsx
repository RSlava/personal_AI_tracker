import { useEffect, useState, useCallback, useRef } from 'react'
import { useParams } from 'react-router-dom'
import { DragDropContext, Droppable, Draggable, DropResult } from '@hello-pangea/dnd'
import { boardsApi, columnsApi, cardsApi, aiApi, Board, Column, Card } from '../api/endpoints'
import { ConfirmDialog } from '../components/ConfirmDialog'
import { LoadingSpinner } from '../components/LoadingSpinner'
import { SearchBar } from '../components/SearchBar'

interface ChatMsg {
  role: 'user' | 'assistant';
  content: string;
  actions?: { action_type: string; description: string; result: string }[];
}

export function BoardView() {
  const { id } = useParams<{ id: string }>();
  const boardId = Number(id);
  const [board, setBoard] = useState<Board | null>(null);
  const [columns, setColumns] = useState<Column[]>([]);
  const [cards, setCards] = useState<Record<number, Card[]>>({});
  const [newColTitle, setNewColTitle] = useState('');
  const [newCardTitle, setNewCardTitle] = useState<Record<number, string>>({});
  const [editingCard, setEditingCard] = useState<{ id: number; title: string; description: string; due_date: string | null } | null>(null);
  const [aiOpen, setAiOpen] = useState(false);
  const [chatInput, setChatInput] = useState('');
  const [chatHistory, setChatHistory] = useState<ChatMsg[]>([]);
  const [aiConfig, setAiConfig] = useState({ api_base: 'https://api.openai.com/v1', api_key: '', model: 'gpt-4o-mini' });
  const [aiLoading, setAiLoading] = useState(false);
  const [loading, setLoading] = useState(true);
  const [deleteColId, setDeleteColId] = useState<number | null>(null);
  const [deleteCardId, setDeleteCardId] = useState<{ colId: number; cardId: number } | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const chatEndRef = useRef<HTMLDivElement>(null);
  const cardInputRefs = useRef<Record<number, HTMLInputElement | null>>({});

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory]);

  const loadBoard = useCallback(async () => {
    setLoading(true);
    const boardRes = await boardsApi.get(boardId);
    setBoard(boardRes.data);
    const colsRes = await columnsApi.list(boardId);
    const cols = colsRes.data;
    setColumns(cols);

    const cardsMap: Record<number, Card[]> = {};
    await Promise.all(cols.map(async (col) => {
      const cardsRes = await cardsApi.list(boardId, col.id);
      cardsMap[col.id] = cardsRes.data;
    }));
    setCards(cardsMap);
    setLoading(false);
  }, [boardId]);

  useEffect(() => { loadBoard() }, [loadBoard]);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'n' && !e.ctrlKey && !e.metaKey && columns.length > 0) {
        const target = e.target as HTMLElement;
        if (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA') return;
        e.preventDefault();
        const firstCol = columns[0];
        cardInputRefs.current[firstCol.id]?.focus();
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [columns]);

  const createColumn = async () => {
    if (!newColTitle.trim()) return;
    const res = await columnsApi.create(boardId, { title: newColTitle });
    setColumns(prev => [...prev, res.data]);
    setCards(prev => ({ ...prev, [res.data.id]: [] }));
    setNewColTitle('');
  };

  const confirmDeleteColumn = async () => {
    if (deleteColId === null) return;
    await columnsApi.delete(boardId, deleteColId);
    setColumns(prev => prev.filter(c => c.id !== deleteColId));
    setCards(prev => { const c = { ...prev }; delete c[deleteColId]; return c; });
    setDeleteColId(null);
  };

  const confirmDeleteCard = async () => {
    if (!deleteCardId) return;
    await cardsApi.delete(boardId, deleteCardId.colId, deleteCardId.cardId);
    setCards(prev => ({ ...prev, [deleteCardId.colId]: prev[deleteCardId.colId].filter(c => c.id !== deleteCardId.cardId) }));
    setDeleteCardId(null);
  };

  const createCard = async (colId: number) => {
    const title = newCardTitle[colId];
    if (!title?.trim()) return;
    const res = await cardsApi.create(boardId, colId, { title });
    setCards(prev => ({ ...prev, [colId]: [...(prev[colId] || []), res.data] }));
    setNewCardTitle(prev => ({ ...prev, [colId]: '' }));
  };

  const updateColumnTitle = async (colId: number, title: string) => {
    await columnsApi.update(boardId, colId, { title });
    setColumns(prev => prev.map(c => c.id === colId ? { ...c, title } : c));
  };

  const updateCard = async (colId: number, cardId: number, data: { title?: string; description?: string }) => {
    await cardsApi.update(boardId, colId, cardId, data);
    setCards(prev => ({
      ...prev,
      [colId]: prev[colId].map(c => c.id === cardId ? { ...c, ...data } : c),
    }));
  };

  const onDragEnd = async (result: DropResult) => {
    const { source, destination, draggableId, type } = result;
    if (!destination) return;

    if (type === 'column') {
      const newCols = Array.from(columns);
      const [moved] = newCols.splice(source.index, 1);
      newCols.splice(destination.index, 0, moved);
      setColumns(newCols);
      await Promise.all(newCols.map((col, i) =>
        columnsApi.update(boardId, col.id, { position: i })
      ));
      return;
    }

    const srcColId = Number(source.droppableId);
    const dstColId = Number(destination.droppableId);

    if (srcColId === dstColId) {
      const newCards = Array.from(cards[srcColId] || []);
      const [moved] = newCards.splice(source.index, 1);
      newCards.splice(destination.index, 0, moved);
      setCards(prev => ({ ...prev, [srcColId]: newCards }));
      await Promise.all(newCards.map((card, i) =>
        cardsApi.update(boardId, srcColId, card.id, { position: i })
      ));
    } else {
      const srcCards = Array.from(cards[srcColId] || []);
      const dstCards = Array.from(cards[dstColId] || []);
      const [moved] = srcCards.splice(source.index, 1);
      moved.column_id = dstColId;
      dstCards.splice(destination.index, 0, moved);
      setCards(prev => ({ ...prev, [srcColId]: srcCards, [dstColId]: dstCards }));
      await cardsApi.update(boardId, srcColId, Number(draggableId), { column_id: dstColId, position: destination.index });
      await Promise.all(dstCards.map((card, i) =>
        cardsApi.update(boardId, dstColId, card.id, { position: i })
      ));
      if (srcCards.length > 0) {
        await Promise.all(srcCards.map((card, i) =>
          cardsApi.update(boardId, srcColId, card.id, { position: i })
        ));
      }
    }
  };

  const sendChatMessage = async () => {
    if (!chatInput.trim()) return;
    const userMsg: ChatMsg = { role: 'user', content: chatInput };
    setChatHistory(prev => [...prev, userMsg]);
    setChatInput('');
    setAiLoading(true);
    try {
      const res = await aiApi.suggest(boardId, { ...aiConfig, prompt: userMsg.content });
      const reply: ChatMsg = { role: 'assistant', content: res.data.reply, actions: res.data.actions };
      setChatHistory(prev => [...prev, reply]);
      if (res.data.actions?.length) loadBoard();
    } catch (err: any) {
      setChatHistory(prev => [...prev, { role: 'assistant', content: 'Error: ' + (err.response?.data?.detail || err.message) }]);
    }
    setAiLoading(false);
  };

  if (loading) return <LoadingSpinner message="Loading board..." />;

  return (
    <div style={{ padding: 16 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          <input
            defaultValue={board?.title}
            onBlur={e => board && boardsApi.update(boardId, { title: e.target.value })}
            style={{ fontSize: 20, fontWeight: 500, border: 'none', background: 'transparent', outline: 'none', padding: '4px 8px' }}
          />
        </div>
        <button onClick={() => setAiOpen(!aiOpen)} style={smallBtn}>
          {aiOpen ? 'Close AI' : 'AI Assistant'}
        </button>
      </div>
      {board?.description && <p style={{ margin: '0 0 12px 8px', fontSize: 13, color: '#666' }}>{board.description}</p>}

      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        <SearchBar onSearch={setSearchQuery} />
        <input
          placeholder="New column title"
          value={newColTitle}
          onChange={e => setNewColTitle(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && createColumn()}
          style={{ width: 200, padding: '8px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14 }}
        />
        <button onClick={createColumn} style={smallBtn}>+ Add Column</button>
      </div>

      <div style={{ display: 'flex', gap: 0 }}>
        {aiOpen && (
          <div style={{ width: 340, marginRight: 16, background: '#fff', borderRadius: 6, border: '1px solid #eee', display: 'flex', flexDirection: 'column', alignSelf: 'stretch', maxHeight: '80vh' }}>
            <div style={{ padding: '12px 16px', borderBottom: '1px solid #eee' }}>
              <h3 style={{ margin: '0 0 8px', fontSize: 15, fontWeight: 500 }}>AI Chat</h3>
              <input placeholder="API Base URL" value={aiConfig.api_base} onChange={e => setAiConfig(p => ({ ...p, api_base: e.target.value }))} style={{ ...aiInput, marginBottom: 4, fontSize: 12 }} />
              <input placeholder="API Key" value={aiConfig.api_key} onChange={e => setAiConfig(p => ({ ...p, api_key: e.target.value }))} style={{ ...aiInput, marginBottom: 4, fontSize: 12 }} />
              <input placeholder="Model (e.g. gpt-4o-mini)" value={aiConfig.model} onChange={e => setAiConfig(p => ({ ...p, model: e.target.value }))} style={{ ...aiInput, fontSize: 12 }} />
            </div>
            <div style={{ flex: 1, overflowY: 'auto', padding: '12px 16px', display: 'flex', flexDirection: 'column', gap: 10 }}>
              {chatHistory.length === 0 && <p style={{ color: '#999', fontSize: 13, textAlign: 'center', marginTop: 40 }}>Ask AI about your board</p>}
              {chatHistory.map((msg, i) => (
                <div key={i} style={{ alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start', maxWidth: '85%' }}>
                  <div style={{ fontSize: 11, color: '#888', marginBottom: 2 }}>{msg.role === 'user' ? 'You' : 'AI'}</div>
                  <div style={{ background: msg.role === 'user' ? '#1976d2' : '#f0f0f0', color: msg.role === 'user' ? '#fff' : '#333', borderRadius: 10, padding: '8px 12px', fontSize: 13, whiteSpace: 'pre-wrap', lineHeight: 1.4 }}>
                    {msg.content}
                    {msg.actions && msg.actions.length > 0 && (
                      <div style={{ marginTop: 8, borderTop: '1px solid rgba(0,0,0,0.1)', paddingTop: 6 }}>
                        {msg.actions.map((a, j) => (
                          <div key={j} style={{ fontSize: 12, color: a.result === 'success' ? '#2e7d32' : '#e53935', marginBottom: 2 }}>
                            {a.result === 'success' ? '✓' : '✗'} {a.description}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {aiLoading && (
                <div style={{ alignSelf: 'flex-start' }}>
                  <div style={{ fontSize: 11, color: '#888', marginBottom: 2 }}>AI</div>
                  <div style={{ background: '#f0f0f0', borderRadius: 10, padding: '8px 12px', fontSize: 13, color: '#999' }}>Thinking...</div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>
            <div style={{ padding: '8px 12px', borderTop: '1px solid #eee', display: 'flex', gap: 6 }}>
              <input
                placeholder="Type a message..."
                value={chatInput}
                onChange={e => setChatInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendChatMessage()}
                style={{ flex: 1, padding: '8px 10px', border: '1px solid #ddd', borderRadius: 4, fontSize: 13, outline: 'none' }}
              />
              <button onClick={sendChatMessage} disabled={aiLoading} style={{ ...smallBtn, padding: '8px 12px' }}>Send</button>
            </div>
          </div>
        )}

        <DragDropContext onDragEnd={onDragEnd}>
          <Droppable droppableId="all-columns" direction="horizontal" type="column">
            {(provided) => (
              <div ref={provided.innerRef} {...provided.droppableProps} style={{ display: 'flex', gap: 12, flex: 1, overflowX: 'auto', minHeight: '70vh' }}>
                {columns.map((col, index) => (
                  <Draggable key={col.id} draggableId={`col-${col.id}`} index={index}>
                    {(provided) => (
                      <div
                        ref={provided.innerRef}
                        {...provided.draggableProps}
                        style={{
                          ...provided.draggableProps.style,
                          minWidth: 260,
                          maxWidth: 300,
                          background: '#ebecf0',
                          borderRadius: 6,
                          padding: 8,
                          display: 'flex',
                          flexDirection: 'column',
                        }}
                      >
                        <div {...provided.dragHandleProps} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '4px 8px', marginBottom: 8 }}>
                          <input
                            defaultValue={col.title}
                            onBlur={e => updateColumnTitle(col.id, e.target.value)}
                            style={{ fontWeight: 600, fontSize: 14, border: 'none', background: 'transparent', outline: 'none', padding: 0, width: '70%' }}
                          />
                          <button onClick={() => setDeleteColId(col.id)} style={{ ...iconBtn, color: '#e53935' }}>×</button>
                        </div>

                        <Droppable droppableId={String(col.id)} type="card">
                          {(provided) => (
                            <div ref={provided.innerRef} {...provided.droppableProps} style={{ flex: 1, minHeight: 40 }}>
                              {(cards[col.id] || [])
                                .filter(c => !searchQuery || c.title.toLowerCase().includes(searchQuery.toLowerCase()))
                                .map((card, idx) => (
                                <Draggable key={card.id} draggableId={`card-${card.id}`} index={idx}>
                                  {(provided) => (
                                    <div
                                      ref={provided.innerRef}
                                      {...provided.draggableProps}
                                      {...provided.dragHandleProps}
                                      onClick={() => setEditingCard({ id: card.id, title: card.title, description: card.description, due_date: card.due_date || null })}
                                      style={{
                                        ...provided.draggableProps.style,
                                        background: '#fff',
                                        borderRadius: 4,
                                        padding: '10px 12px',
                                        marginBottom: 6,
                                        boxShadow: '0 1px 2px rgba(0,0,0,0.06)',
                                        cursor: 'pointer',
                                        fontSize: 14,
                                        borderLeft: card.due_date && new Date(card.due_date) < new Date() ? '3px solid #e53935' : '3px solid transparent',
                                      }}
                                    >
                                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                        <div>
                                          <span>{card.title}</span>
                                          {card.due_date && <div style={{ fontSize: 11, color: new Date(card.due_date) < new Date() ? '#e53935' : '#888', marginTop: 4 }}>{new Date(card.due_date).toLocaleDateString()}</div>}
                                        </div>
                                        <button onClick={e => { e.stopPropagation(); setDeleteCardId({ colId: col.id, cardId: card.id }); }} style={{ ...iconBtn, color: '#999', fontSize: 16 }}>×</button>
                                      </div>
                                    </div>
                                  )}
                                </Draggable>
                              ))}
                              {provided.placeholder}
                            </div>
                          )}
                        </Droppable>

                        <div style={{ padding: '4px 8px' }}>
                          <input
                            ref={el => { cardInputRefs.current[col.id] = el; }}
                            placeholder="+ Add card"
                            value={newCardTitle[col.id] || ''}
                            onChange={e => setNewCardTitle(prev => ({ ...prev, [col.id]: e.target.value }))}
                            onKeyDown={e => e.key === 'Enter' && createCard(col.id)}
                            style={{ width: '100%', padding: '6px 8px', border: 'none', borderRadius: 3, fontSize: 13, outline: 'none', background: '#fff' }}
                          />
                        </div>
                      </div>
                    )}
                  </Draggable>
                ))}
                {provided.placeholder}
              </div>
            )}
          </Droppable>
        </DragDropContext>
      </div>

      <ConfirmDialog
        open={deleteColId !== null}
        title="Delete Column"
        message="Are you sure you want to delete this column? All cards in it will be permanently removed."
        onConfirm={confirmDeleteColumn}
        onCancel={() => setDeleteColId(null)}
      />
      <ConfirmDialog
        open={deleteCardId !== null}
        title="Delete Card"
        message="Are you sure you want to delete this card?"
        onConfirm={confirmDeleteCard}
        onCancel={() => setDeleteCardId(null)}
      />

      {editingCard && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }} onClick={() => setEditingCard(null)}>
          <div style={{ background: '#fff', borderRadius: 8, padding: 24, width: 400, maxWidth: '90%' }} onClick={e => e.stopPropagation()}>
            <input
              value={editingCard.title}
              onChange={e => setEditingCard(p => p ? { ...p, title: e.target.value } : null)}
              style={{ width: '100%', padding: '8px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 16, marginBottom: 12, boxSizing: 'border-box' }}
            />
            <textarea
              value={editingCard.description}
              onChange={e => setEditingCard(p => p ? { ...p, description: e.target.value } : null)}
              rows={4}
              placeholder="Description"
              style={{ width: '100%', padding: '8px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14, resize: 'vertical', marginBottom: 12, boxSizing: 'border-box' }}
            />
            <input
              type="date"
              value={editingCard.due_date ? editingCard.due_date.slice(0, 10) : ''}
              onChange={e => setEditingCard(p => p ? { ...p, due_date: e.target.value ? new Date(e.target.value).toISOString() : null } : null)}
              style={{ width: '100%', padding: '8px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14, marginBottom: 12, boxSizing: 'border-box' }}
            />
            <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
              <button onClick={() => setEditingCard(null)} style={{ ...smallBtn, background: '#f5f5f5', color: '#333' }}>Cancel</button>
              <button onClick={async () => {
                if (!editingCard) return;
                const colId = Object.entries(cards).find(([, list]) => list.some(c => c.id === editingCard.id))?.[0];
                if (colId) {
                  const updateData: any = { title: editingCard.title, description: editingCard.description };
                  if (editingCard.due_date !== undefined) updateData.due_date = editingCard.due_date;
                  await updateCard(Number(colId), editingCard.id, updateData);
                }
                setEditingCard(null);
              }} style={smallBtn}>Save</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

const smallBtn: React.CSSProperties = {
  background: '#1976d2',
  color: '#fff',
  border: 'none',
  borderRadius: 4,
  padding: '8px 16px',
  cursor: 'pointer',
  fontSize: 13,
};

const iconBtn: React.CSSProperties = {
  background: 'none',
  border: 'none',
  cursor: 'pointer',
  padding: '2px 6px',
  fontSize: 18,
  lineHeight: 1,
};

const aiInput: React.CSSProperties = {
  display: 'block',
  width: '100%',
  padding: '8px 10px',
  border: '1px solid #ddd',
  borderRadius: 4,
  fontSize: 13,
  boxSizing: 'border-box',
};
