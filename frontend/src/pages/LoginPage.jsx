import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/AuthContext'

export default function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await login(email.trim().toLowerCase(), password)
      navigate('/', { replace: true })
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-100 to-slate-200 px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="text-2xl font-semibold text-slate-900">Knowledge Factory</div>
          <div className="text-sm text-slate-500 mt-1">Internship Management Platform</div>
        </div>
        <div className="card">
          <h1 className="text-xl font-semibold mb-1">Sign in</h1>
          <p className="text-sm text-slate-500 mb-5">
            Use your assigned email and the password you set up.
          </p>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="label">Email</label>
              <input
                type="email"
                required
                autoFocus
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="input"
                placeholder="you@org.com"
              />
            </div>
            <div>
              <label className="label">Password</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="input"
              />
            </div>

            {error && (
              <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded p-3">
                {error}
              </div>
            )}

            <button type="submit" disabled={busy} className="btn-primary w-full">
              {busy ? 'Signing in…' : 'Sign in'}
            </button>
          </form>

          <div className="mt-4 text-center text-sm">
            <Link to="/forgot-password" className="text-brand-600 hover:underline">
              Forgot password?
            </Link>
          </div>

          {/* DEV-ONLY: quick login for the three seeded test accounts.
              Remove this block before production. */}
          {import.meta.env.DEV && (
            <div className="mt-6 pt-4 border-t border-dashed border-slate-200">
              <div className="text-xs uppercase tracking-wide text-slate-400 mb-2">
                Dev quick-login (Pass@123)
              </div>
              <div className="grid grid-cols-3 gap-2">
                {[
                  { label: 'Admin',  email: 'pravalikan@coastalseven.com',        tone: 'bg-blue-50 text-blue-700 border-blue-200' },
                  { label: 'TL',     email: 'tl.pravalikan@coastalseven.com',     tone: 'bg-amber-50 text-amber-700 border-amber-200' },
                  { label: 'Intern', email: 'intern.pravalikan@coastalseven.com', tone: 'bg-green-50 text-green-700 border-green-200' },
                ].map((a) => (
                  <button
                    key={a.email}
                    type="button"
                    onClick={() => { setEmail(a.email); setPassword('Pass@123') }}
                    className={`text-xs font-medium py-2 px-2 border rounded ${a.tone} hover:opacity-80`}
                  >
                    {a.label}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        <p className="text-xs text-slate-500 text-center mt-6">
          Accounts are created by Admin or Technical Leads only. There is no public signup.
        </p>
      </div>
    </div>
  )
}
