import { useState } from 'react'
import { Outlet } from 'react-router'
import { useAuth } from '../auth/auth.js'

// The bar at the top of every page that needs a login.
export default function AppLayout() {
  const { user, logout } = useAuth()
  const [error, setError] = useState('')

  async function handleLogout() {
    setError('')
    try {
      await logout() // ProtectedRoute then sends them to the login page
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <>
      <header className="flex items-center justify-between border-b border-stone-200 bg-white px-6 py-3">
        <p>
          <span className="font-medium">{user.username}</span>{' '}
          <span className="text-sm text-stone-600">({user.role.toLowerCase()})</span>
        </p>
        <button onClick={handleLogout} className="rounded-lg border border-stone-300 px-4 py-2 font-medium">
          Logout
        </button>
      </header>
      {error && <p role="alert" className="px-6 pt-4 text-red-700">{error}</p>}
      <Outlet />
    </>
  )
}
