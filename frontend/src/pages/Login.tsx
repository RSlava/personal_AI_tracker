import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useNavigate } from 'react-router-dom'

export function Login() {
  const { login, register } = useAuth()
  const navigate = useNavigate()
  const [isRegister, setIsRegister] = useState(false)
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      if (isRegister) {
        await register(username, email, password)
      } else {
        await login(username, password)
      }
      navigate('/')
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'An error occurred')
    }
  }

  return (
    <div style={{ maxWidth: 400, margin: '60px auto', padding: 24, background: 'var(--bg-card)', borderRadius: 8, border: '1px solid var(--border-light)', color: 'var(--text)' }}>
      <h2 style={{ margin: '0 0 20px', fontWeight: 500, fontSize: 20 }}>{isRegister ? 'Register' : 'Login'}</h2>
      <form onSubmit={handleSubmit}>
        <input
          placeholder="Username"
          value={username}
          onChange={e => setUsername(e.target.value)}
          style={inputStyle}
          required
        />
        {isRegister && (
          <input
            placeholder="Email"
            type="email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            style={inputStyle}
            required
          />
        )}
        <input
          placeholder="Password"
          type="password"
          value={password}
          onChange={e => setPassword(e.target.value)}
          style={inputStyle}
          required
        />
        {error && <p style={{ color: 'var(--danger)', fontSize: 13, marginBottom: 12 }}>{error}</p>}
        <button type="submit" style={btnStyle}>{isRegister ? 'Register' : 'Login'}</button>
      </form>
      <p style={{ marginTop: 16, fontSize: 13, textAlign: 'center', color: 'var(--text-muted)' }}>
        {isRegister ? 'Already have an account?' : "Don't have an account?"}{' '}
        <button onClick={() => setIsRegister(!isRegister)} style={{ background: 'none', border: 'none', color: 'var(--primary)', cursor: 'pointer', fontSize: 13, textDecoration: 'underline' }}>
          {isRegister ? 'Login' : 'Register'}
        </button>
      </p>
    </div>
  )
}

const inputStyle: React.CSSProperties = {
  display: 'block', width: '100%', padding: '10px 12px', marginBottom: 12,
  border: '1px solid var(--border)', borderRadius: 4, fontSize: 14, boxSizing: 'border-box',
  background: 'var(--bg-input)', color: 'var(--text)',
}

const btnStyle: React.CSSProperties = {
  width: '100%', background: 'var(--primary)', color: 'var(--primary-text)', border: 'none',
  borderRadius: 4, padding: '10px 20px', cursor: 'pointer', fontSize: 14,
}
