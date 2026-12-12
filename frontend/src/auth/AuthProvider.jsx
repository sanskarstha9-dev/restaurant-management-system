import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client.js'
import { AuthContext } from './auth.js'

/*
 * Remembers who is logged in and shares it with every page.
 *
 * The login itself is a cookie, so it is still there after a page refresh.
 * React's memory is not, so when the app starts we ask Django "who am I?".
 */
export default function AuthProvider({ children }) {
  const [user, setUser] = useState(null) // null = nobody is logged in
  const [status, setStatus] = useState('loading') // 'loading', 'ready' or 'error'

  const checkLogin = useCallback(() => {
    return api
      .get('/auth/me/')
      .then((me) => {
        setUser(me)
        setStatus('ready')
      })
      .catch((error) => {
        // 403 only means "not logged in". Anything else is a real problem,
        // e.g. Django is not running, so we must not say they are logged out.
        setUser(null)
        setStatus(error.status === 403 ? 'ready' : 'error')
      })
  }, [])

  useEffect(() => {
    checkLogin()
  }, [checkLogin])

  async function login(username, password) {
    setUser(await api.post('/auth/login/', { username, password }))
    setStatus('ready')
  }

  async function logout() {
    try {
      await api.post('/auth/logout/')
    } catch (error) {
      // 403 means the login had already ended, so we are logged out anyway.
      if (error.status !== 403) throw error
    }
    setUser(null)
  }

  return (
    <AuthContext value={{ user, status, checkLogin, login, logout }}>{children}</AuthContext>
  )
}
