import { useState } from 'react'
import { Link, Outlet } from 'react-router'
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
      <header className="flex items-center justify-between gap-4 border-b border-stone-200 bg-white px-6 py-3 print:hidden">
        <p>
          <span className="font-medium">{user.username}</span>{' '}
          <span className="text-sm text-stone-600">({user.role.toLowerCase()})</span>
        </p>
        <div className="flex items-center gap-4">
          {user.role !== 'STAFF' && (
            <Link to="/menu-qr" className="inline-flex min-h-11 items-center text-orange-800 underline">
              Menu QR
            </Link>
          )}
          <button
            onClick={handleLogout}
            className="min-h-11 rounded-lg border border-stone-300 px-4 font-medium hover:bg-stone-100"
          >
            Logout
          </button>
        </div>
      </header>
      {error && <p role="alert" className="px-6 pt-4 text-red-700">{error}</p>}
      <Outlet />
    </>
  )
}
