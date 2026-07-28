interface ConfirmDialogProps {
  open: boolean
  title: string
  message: string
  onConfirm: () => void
  onCancel: () => void
}

export function ConfirmDialog({ open, title, message, onConfirm, onCancel }: ConfirmDialogProps) {
  if (!open) return null
  return (
    <div style={{ position: 'fixed', inset: 0, background: 'var(--bg-modal-overlay)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}>
      <div style={{ background: 'var(--bg-card)', borderRadius: 8, padding: 24, maxWidth: 400, width: '90%', boxShadow: '0 4px 12px rgba(0,0,0,0.15)', color: 'var(--text)' }}>
        <h3 style={{ margin: '0 0 8px', fontWeight: 500, fontSize: 16 }}>{title}</h3>
        <p style={{ margin: '0 0 20px', fontSize: 14, color: 'var(--text-muted)' }}>{message}</p>
        <div style={{ display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
          <button onClick={onCancel} style={{ padding: '8px 16px', border: '1px solid var(--border)', borderRadius: 4, background: 'var(--bg-cancel)', cursor: 'pointer', fontSize: 13, color: 'var(--text)' }}>Cancel</button>
          <button onClick={onConfirm} style={{ padding: '8px 16px', border: 'none', borderRadius: 4, background: 'var(--danger)', color: '#fff', cursor: 'pointer', fontSize: 13 }}>Delete</button>
        </div>
      </div>
    </div>
  )
}
