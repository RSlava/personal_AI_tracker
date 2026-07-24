# Dark Theme Feature Summary

## Pipeline

| Step | Status | Details |
|------|--------|---------|
| Issue | ✅ | [#2](https://github.com/RSlava/personal_AI_tracker/issues/2) |
| Branch | ✅ | `feature/dark-theme` |
| Commit | ✅ | `2d68a80` |
| Build | ✅ | `npm run build` passes |
| TypeScript | ✅ | `npx tsc --noEmit` passes |
| PR | ✅ | [#3](https://github.com/RSlava/personal_AI_tracker/pull/3) |

## Phase 7 — Summary

**What was done:**
- Created `ThemeContext.tsx` with React Context for theme state management
- Created `index.css` with CSS variables for light/dark themes
- Updated `main.tsx` to wrap app with ThemeProvider
- Updated `App.tsx` with sun/moon toggle button in header
- Updated `BoardList.tsx` to use CSS variables
- Updated `BoardView.tsx` to use CSS variables

**Files created/modified:**
| File | Action | Description |
|------|--------|-------------|
| `frontend/src/ThemeContext.tsx` | Created | Theme context with toggle and localStorage persistence |
| `frontend/src/index.css` | Created | CSS variables for light/dark themes |
| `frontend/src/main.tsx` | Modified | Wrap with ThemeProvider, import CSS |
| `frontend/src/App.tsx` | Modified | Add toggle button, use CSS variables |
| `frontend/src/pages/BoardList.tsx` | Modified | Use CSS variables |
| `frontend/src/pages/BoardView.tsx` | Modified | Use CSS variables |

**Possible issues:**
- No known limitations
- Theme preference persists in localStorage
- Smooth transition between themes with CSS transition

## Diff

```diff
diff --git a/frontend/src/App.tsx b/frontend/src/App.tsx
index dc4419b..41d16cc 100644
--- a/frontend/src/App.tsx
+++ b/frontend/src/App.tsx
@@ -1,12 +1,30 @@
 import { Routes, Route } from 'react-router-dom'
+import { useTheme } from './ThemeContext'
 import { BoardList } from './pages/BoardList'
 import { BoardView } from './pages/BoardView'
 
 function App() {
+  const { theme, toggleTheme } = useTheme()
+
   return (
-    <div style={{ minHeight: '100vh', background: '#f5f5f5' }}>
-      <div style={{ padding: '12px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #e0e0e0', background: '#fff' }}>
+    <div style={{ minHeight: '100vh', background: 'var(--bg)', color: 'var(--text)', transition: 'background 0.2s, color 0.2s' }}>
+      <div style={{ padding: '12px 24px', display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--border-header)', background: 'var(--bg-header)' }}>
         <h2 style={{ margin: 0, fontWeight: 500, fontSize: 18 }}>Kanban Board</h2>
+        <button
+          onClick={toggleTheme}
+          style={{
+            background: 'none',
+            border: 'none',
+            cursor: 'pointer',
+            fontSize: 20,
+            padding: '4px 8px',
+            borderRadius: 4,
+            color: 'var(--text)',
+          }}
+          title={theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode'}
+        >
+          {theme === 'light' ? '🌙' : '☀️'}
+        </button>
       </div>
       <Routes>
         <Route path="/" element={<BoardList />} />
diff --git a/frontend/src/ThemeContext.tsx b/frontend/src/ThemeContext.tsx
new file mode 100644
index 0000000..3f5dd90
--- /dev/null
+++ b/frontend/src/ThemeContext.tsx
@@ -0,0 +1,44 @@
+import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
+
+type Theme = 'light' | 'dark'
+
+interface ThemeContextType {
+  theme: Theme
+  toggleTheme: () => void
+}
+
+const ThemeContext = createContext<ThemeContextType | undefined>(undefined)
+
+export function ThemeProvider({ children }: { children: ReactNode }) {
+  const [theme, setTheme] = useState<Theme>(() => {
+    const saved = localStorage.getItem('theme')
+    return (saved === 'dark' || saved === 'light') ? saved : 'light'
+  })
+
+  useEffect(() => {
+    localStorage.setItem('theme', theme)
+    if (theme === 'dark') {
+      document.body.classList.add('dark')
+    } else {
+      document.body.classList.remove('dark')
+    }
+  }, [theme])
+
+  const toggleTheme = () => {
+    setTheme(prev => prev === 'light' ? 'dark' : 'light')
+  }
+
+  return (
+    <ThemeContext.Provider value={{ theme, toggleTheme }}>
+      {children}
+    </ThemeContext.Provider>
+  )
+}
+
+export function useTheme() {
+  const context = useContext(ThemeContext)
+  if (!context) {
+    throw new Error('useTheme must be used within a ThemeProvider')
+  }
+  return context
+}
diff --git a/frontend/src/index.css b/frontend/src/index.css
new file mode 100644
index 0000000..fe2dfb0
--- /dev/null
+++ b/frontend/src/index.css
@@ -0,0 +1,51 @@
+:root {
+  --bg: #f5f5f5;
+  --bg-header: #fff;
+  --bg-card: #fff;
+  --bg-column: #ebecf0;
+  --bg-input: #fff;
+  --bg-modal-overlay: rgba(0, 0, 0, 0.3);
+  --bg-ai-message: #f0f0f0;
+  --bg-cancel: #f5f5f5;
+
+  --text: #333;
+  --text-muted: #888;
+  --text-muted-2: #999;
+
+  --border: #ddd;
+  --border-light: #eee;
+  --border-header: #e0e0e0;
+
+  --primary: #1976d2;
+  --primary-text: #fff;
+
+  --danger: #e53935;
+
+  --shadow-card: 0 1px 2px rgba(0, 0, 0, 0.06);
+}
+
+body.dark {
+  --bg: #1a1a2e;
+  --bg-header: #16213e;
+  --bg-card: #1f2937;
+  --bg-column: #111827;
+  --bg-input: #374151;
+  --bg-modal-overlay: rgba(0, 0, 0, 0.7);
+  --bg-ai-message: #374151;
+  --bg-cancel: #4b5563;
+
+  --text: #e5e7eb;
+  --text-muted: #9ca3af;
+  --text-muted-2: #6b7280;
+
+  --border: #4b5563;
+  --border-light: #374151;
+  --border-header: #1f2937;
+
+  --primary: #3b82f6;
+  --primary-text: #fff;
+
+  --danger: #ef4444;
+
+  --shadow-card: 0 1px 3px rgba(0, 0, 0, 0.3);
+}
diff --git a/frontend/src/main.tsx b/frontend/src/main.tsx
index ab6831d..7fe54d7 100644
--- a/frontend/src/main.tsx
+++ b/frontend/src/main.tsx
@@ -1,12 +1,16 @@
 import React from 'react'
 import ReactDOM from 'react-dom/client'
 import { BrowserRouter } from 'react-router-dom'
+import { ThemeProvider } from './ThemeContext'
 import App from './App'
+import './index.css'
 
 ReactDOM.createRoot(document.getElementById('root')!).render(
   <React.StrictMode>
-    <BrowserRouter>
-      <App />
-    </BrowserRouter>
+    <ThemeProvider>
+      <BrowserRouter>
+        <App />
+      </BrowserRouter>
+    </ThemeProvider>
   </React.StrictMode>,
 )
diff --git a/frontend/src/pages/BoardList.tsx b/frontend/src/pages/BoardList.tsx
index b688714..cc392e9 100644
--- a/frontend/src/pages/BoardList.tsx
+++ b/frontend/src/pages/BoardList.tsx
@@ -38,14 +38,14 @@ export function BoardList() {
           value={title}
           onChange={e => setTitle(e.target.value)}
           onKeyDown={e => e.key === 'Enter' && createBoard()}
-          style={{ flex: 1, padding: '10px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14 }}
+          style={{ flex: 1, padding: '10px 12px', border: '1px solid var(--border)', borderRadius: 4, fontSize: 14, background: 'var(--bg-input)', color: 'var(--text)' }}
         />
         <button onClick={createBoard} style={btnStyle}>Create Board</button>
       </div>
 
-      {error && <p style={{ color: 'red', fontSize: 13, marginBottom: 12 }}>{error}</p>}
+      {error && <p style={{ color: 'var(--danger)', fontSize: 13, marginBottom: 12 }}>{error}</p>}
 
-      {boards.length === 0 && !error && <p style={{ color: '#888' }}>No boards yet. Create one above.</p>}
+      {boards.length === 0 && !error && <p style={{ color: 'var(--text-muted)' }}>No boards yet. Create one above.</p>}
 
       {boards.map(board => (
         <div
@@ -53,18 +53,18 @@ export function BoardList() {
           onClick={() => navigate(`/board/${board.id}`)}
           style={{
             padding: '16px 20px',
-            background: '#fff',
+            background: 'var(--bg-card)',
             borderRadius: 6,
             marginBottom: 8,
             cursor: 'pointer',
             display: 'flex',
             justifyContent: 'space-between',
             alignItems: 'center',
-            border: '1px solid #eee',
+            border: '1px solid var(--border-light)',
           }}
         >
           <span style={{ fontSize: 16 }}>{board.title}</span>
-          <button onClick={e => deleteBoard(board.id, e)} style={{ ...smallBtn, color: '#e53935' }}>Delete</button>
+          <button onClick={e => deleteBoard(board.id, e)} style={{ ...smallBtn, color: 'var(--danger)' }}>Delete</button>
         </div>
       ))}
     </div>
@@ -72,8 +72,8 @@ export function BoardList() {
 }
 
 const btnStyle: React.CSSProperties = {
-  background: '#1976d2',
-  color: '#fff',
+  background: 'var(--primary)',
+  color: 'var(--primary-text)',
   border: 'none',
   borderRadius: 4,
   padding: '10px 20px',
diff --git a/frontend/src/pages/BoardView.tsx b/frontend/src/pages/BoardView.tsx
index 7615790..b29cc73 100644
--- a/frontend/src/pages/BoardView.tsx
+++ b/frontend/src/pages/BoardView.tsx
@@ -153,7 +153,7 @@ export function BoardView() {
           <input
             defaultValue={board?.title}
             onBlur={e => board && boardsApi.update(boardId, { title: e.target.value })}
-            style={{ fontSize: 20, fontWeight: 500, border: 'none', background: 'transparent', outline: 'none', padding: '4px 8px' }}
+            style={{ fontSize: 20, fontWeight: 500, border: 'none', background: 'transparent', outline: 'none', padding: '4px 8px', color: 'var(--text)' }}
           />
         </div>
         <button onClick={() => setAiOpen(!aiOpen)} style={smallBtn}>
@@ -167,43 +167,43 @@ export function BoardView() {
           value={newColTitle}
           onChange={e => setNewColTitle(e.target.value)}
           onKeyDown={e => e.key === 'Enter' && createColumn()}
-          style={{ flex: 1, padding: '8px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14 }}
+          style={{ flex: 1, padding: '8px 12px', border: '1px solid var(--border)', borderRadius: 4, fontSize: 14, background: 'var(--bg-input)', color: 'var(--text)' }}
         />
         <button onClick={createColumn} style={smallBtn}>+ Add Column</button>
       </div>
 
       <div style={{ display: 'flex', gap: 0 }}>
         {aiOpen && (
-          <div style={{ width: 340, marginRight: 16, background: '#fff', borderRadius: 6, border: '1px solid #eee', display: 'flex', flexDirection: 'column', alignSelf: 'stretch', maxHeight: '80vh' }}>
-            <div style={{ padding: '12px 16px', borderBottom: '1px solid #eee' }}>
+          <div style={{ width: 340, marginRight: 16, background: 'var(--bg-card)', borderRadius: 6, border: '1px solid var(--border-light)', display: 'flex', flexDirection: 'column', alignSelf: 'stretch', maxHeight: '80vh' }}>
+            <div style={{ padding: '12px 16px', borderBottom: '1px solid var(--border-light)' }}>
               <h3 style={{ margin: '0 0 8px', fontSize: 15, fontWeight: 500 }}>AI Chat</h3>
               <input placeholder="API Base URL" value={aiConfig.api_base} onChange={e => setAiConfig(p => ({ ...p, api_base: e.target.value }))} style={{ ...aiInput, marginBottom: 4, fontSize: 12 }} />
               <input placeholder="API Key" value={aiConfig.api_key} onChange={e => setAiConfig(p => ({ ...p, api_key: e.target.value }))} style={{ ...aiInput, marginBottom: 4, fontSize: 12 }} />
               <input placeholder="Model (e.g. gpt-4o-mini)" value={aiConfig.model} onChange={e => setAiConfig(p => ({ ...p, model: e.target.value }))} style={{ ...aiInput, fontSize: 12 }} />
             </div>
             <div style={{ flex: 1, overflowY: 'auto', padding: '12px 16px', display: 'flex', flexDirection: 'column', gap: 10 }}>
-              {chatHistory.length === 0 && <p style={{ color: '#999', fontSize: 13, textAlign: 'center', marginTop: 40 }}>Ask AI about your board</p>}
+              {chatHistory.length === 0 && <p style={{ color: 'var(--text-muted-2)', fontSize: 13, textAlign: 'center', marginTop: 40 }}>Ask AI about your board</p>}
               {chatHistory.map((msg, i) => (
                 <div key={i} style={{ alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start', maxWidth: '85%' }}>
-                  <div style={{ fontSize: 11, color: '#888', marginBottom: 2 }}>{msg.role === 'user' ? 'You' : 'AI'}</div>
-                  <div style={{ background: msg.role === 'user' ? '#1976d2' : '#f0f0f0', color: msg.role === 'user' ? '#fff' : '#333', borderRadius: 10, padding: '8px 12px', fontSize: 13, whiteSpace: 'pre-wrap', lineHeight: 1.4 }}>{msg.content}</div>
+                  <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 2 }}>{msg.role === 'user' ? 'You' : 'AI'}</div>
+                  <div style={{ background: msg.role === 'user' ? 'var(--primary)' : 'var(--bg-ai-message)', color: msg.role === 'user' ? 'var(--primary-text)' : 'var(--text)', borderRadius: 10, padding: '8px 12px', fontSize: 13, whiteSpace: 'pre-wrap', lineHeight: 1.4 }}>{msg.content}</div>
                 </div>
               ))}
               {aiLoading && (
                 <div style={{ alignSelf: 'flex-start' }}>
-                  <div style={{ fontSize: 11, color: '#888', marginBottom: 2 }}>AI</div>
-                  <div style={{ background: '#f0f0f0', borderRadius: 10, padding: '8px 12px', fontSize: 13, color: '#999' }}>Thinking...</div>
+                  <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 2 }}>AI</div>
+                  <div style={{ background: 'var(--bg-ai-message)', borderRadius: 10, padding: '8px 12px', fontSize: 13, color: 'var(--text-muted-2)' }}>Thinking...</div>
                 </div>
               )}
               <div ref={chatEndRef} />
             </div>
-            <div style={{ padding: '8px 12px', borderTop: '1px solid #eee', display: 'flex', gap: 6 }}>
+            <div style={{ padding: '8px 12px', borderTop: '1px solid var(--border-light)', display: 'flex', gap: 6 }}>
               <input
                 placeholder="Type a message..."
                 value={chatInput}
                 onChange={e => setChatInput(e.target.value)}
                 onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendChatMessage()}
-                style={{ flex: 1, padding: '8px 10px', border: '1px solid #ddd', borderRadius: 4, fontSize: 13, outline: 'none' }}
+                style={{ flex: 1, padding: '8px 10px', border: '1px solid var(--border)', borderRadius: 4, fontSize: 13, outline: 'none', background: 'var(--bg-input)', color: 'var(--text)' }}
               />
               <button onClick={sendChatMessage} disabled={aiLoading} style={{ ...smallBtn, padding: '8px 12px' }}>Send</button>
             </div>
@@ -224,7 +224,7 @@ export function BoardView() {
                           ...provided.draggableProps.style,
                           minWidth: 260,
                           maxWidth: 300,
-                          background: '#ebecf0',
+                          background: 'var(--bg-column)',
                           borderRadius: 6,
                           padding: 8,
                           display: 'flex',
@@ -235,9 +235,9 @@ export function BoardView() {
                           <input
                             defaultValue={col.title}
                             onBlur={e => updateColumnTitle(col.id, e.target.value)}
-                            style={{ fontWeight: 600, fontSize: 14, border: 'none', background: 'transparent', outline: 'none', padding: 0, width: '70%' }}
+                            style={{ fontWeight: 600, fontSize: 14, border: 'none', background: 'transparent', outline: 'none', padding: 0, width: '70%', color: 'var(--text)' }}
                           />
-                          <button onClick={() => deleteColumn(col.id)} style={{ ...iconBtn, color: '#e53935' }}>×</button>
+                          <button onClick={() => deleteColumn(col.id)} style={{ ...iconBtn, color: 'var(--danger)' }}>×</button>
                         </div>
 
                         <Droppable droppableId={String(col.id)} type="card">
@@ -253,18 +253,18 @@ export function BoardView() {
                                       onClick={() => setEditingCard({ id: card.id, title: card.title, description: card.description })}
                                       style={{
                                         ...provided.draggableProps.style,
-                                        background: '#fff',
+                                        background: 'var(--bg-card)',
                                         borderRadius: 4,
                                         padding: '10px 12px',
                                         marginBottom: 6,
-                                        boxShadow: '0 1px 2px rgba(0,0,0,0.06)',
+                                        boxShadow: 'var(--shadow-card)',
                                         cursor: 'pointer',
                                         fontSize: 14,
                                       }}
                                     >
                                       <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                                         <span>{card.title}</span>
-                                        <button onClick={e => { e.stopPropagation(); deleteCard(col.id, card.id); }} style={{ ...iconBtn, color: '#999', fontSize: 16 }}>×</button>
+                                        <button onClick={e => { e.stopPropagation(); deleteCard(col.id, card.id); }} style={{ ...iconBtn, color: 'var(--text-muted-2)', fontSize: 16 }}>×</button>
                                       </div>
                                     </div>
                                   )}
@@ -281,7 +281,7 @@ export function BoardView() {
                             value={newCardTitle[col.id] || ''}
                             onChange={e => setNewCardTitle(prev => ({ ...prev, [col.id]: e.target.value }))}
                             onKeyDown={e => e.key === 'Enter' && createCard(col.id)}
-                            style={{ width: '100%', padding: '6px 8px', border: 'none', borderRadius: 3, fontSize: 13, outline: 'none', background: '#fff' }}
+                            style={{ width: '100%', padding: '6px 8px', border: 'none', borderRadius: 3, fontSize: 13, outline: 'none', background: 'var(--bg-input)', color: 'var(--text)' }}
                           />
                         </div>
                       </div>
@@ -296,22 +296,22 @@ export function BoardView() {
       </div>
 
       {editingCard && (
-        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }} onClick={() => setEditingCard(null)}>
-          <div style={{ background: '#fff', borderRadius: 8, padding: 24, width: 400, maxWidth: '90%' }} onClick={e => e.stopPropagation()}>
+        <div style={{ position: 'fixed', inset: 0, background: 'var(--bg-modal-overlay)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }} onClick={() => setEditingCard(null)}>
+          <div style={{ background: 'var(--bg-card)', borderRadius: 8, padding: 24, width: 400, maxWidth: '90%' }} onClick={e => e.stopPropagation()}>
             <input
               value={editingCard.title}
               onChange={e => setEditingCard(p => p ? { ...p, title: e.target.value } : null)}
-              style={{ width: '100%', padding: '8px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 16, marginBottom: 12, boxSizing: 'border-box' }}
+              style={{ width: '100%', padding: '8px 12px', border: '1px solid var(--border)', borderRadius: 4, fontSize: 16, marginBottom: 12, boxSizing: 'border-box', background: 'var(--bg-input)', color: 'var(--text)' }}
             />
             <textarea
               value={editingCard.description}
               onChange={e => setEditingCard(p => p ? { ...p, description: e.target.value } : null)}
               rows={4}
               placeholder="Description"
-              style={{ width: '100%', padding: '8px 12px', border: '1px solid #ddd', borderRadius: 4, fontSize: 14, resize: 'vertical', marginBottom: 12, boxSizing: 'border-box' }}
+              style={{ width: '100%', padding: '8px 12px', border: '1px solid var(--border)', borderRadius: 4, fontSize: 14, resize: 'vertical', marginBottom: 12, boxSizing: 'border-box', background: 'var(--bg-input)', color: 'var(--text)' }}
             />
             <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
-              <button onClick={() => setEditingCard(null)} style={{ ...smallBtn, background: '#f5f5f5', color: '#333' }}>Cancel</button>
+              <button onClick={() => setEditingCard(null)} style={{ ...smallBtn, background: 'var(--bg-cancel)', color: 'var(--text)' }}>Cancel</button>
               <button onClick={async () => {
                 if (!editingCard) return;
                 const colId = Object.entries(cards).find(([, list]) => list.some(c => c.id === editingCard.id))?.[0];
@@ -329,8 +329,8 @@ export function BoardView() {
 }
 
 const smallBtn: React.CSSProperties = {
-  background: '#1976d2',
-  color: '#fff',
+  background: 'var(--primary)',
+  color: 'var(--primary-text)',
   border: 'none',
   borderRadius: 4,
   padding: '8px 16px',
@@ -351,8 +351,10 @@ const aiInput: React.CSSProperties = {
   display: 'block',
   width: '100%',
   padding: '8px 10px',
-  border: '1px solid #ddd',
+  border: '1px solid var(--border)',
   borderRadius: 4,
   fontSize: 13,
   boxSizing: 'border-box',
+  background: 'var(--bg-input)',
+  color: 'var(--text)',
 };
```
