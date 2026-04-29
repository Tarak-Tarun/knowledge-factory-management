import { createContext, useContext, useEffect, useState } from 'react'
import api from '../lib/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem('kf_user')
    return raw ? JSON.parse(raw) : null
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('kf_token')
    if (!token) { setLoading(false); return }
    api.get('/auth/me')
      .then((r) => {
        setUser(r.data)
        localStorage.setItem('kf_user', JSON.stringify(r.data))
      })
      .catch(() => {
        localStorage.removeItem('kf_token')
        localStorage.removeItem('kf_user')
        setUser(null)
      })
      .finally(() => setLoading(false))
  }, [])

  async function login(email, password) {
    const { data } = await api.post('/auth/login', { email, password })
    localStorage.setItem('kf_token', data.access_token)
    localStorage.setItem('kf_user', JSON.stringify(data.user))
    setUser(data.user)
    return data.user
  }

  function logout() {
    api.post('/auth/logout').catch(() => {})
    localStorage.removeItem('kf_token')
    localStorage.removeItem('kf_user')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
