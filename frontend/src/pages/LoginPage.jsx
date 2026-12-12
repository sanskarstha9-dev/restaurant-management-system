import { useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router'
import { homeFor, useAuth } from '../auth/auth.js'

const inputStyle = 'mt-1 w-full rounded-lg border border-stone-300 bg-white px-3 py-2'

export default function LoginPage() {
  const { user, status, login } = useAuth()
  const location = useLocation()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [isSending, setIsSending] = useState(false)

  if (status === 'loading') {
    return <p className="p-6 text-stone-600">Loading...</p>
  }

  // Already logged in, or the login just worked: go to the page they wanted,
  // or to the home page of their role.
  if (user) {
    return <Navigate to={location.state?.from ?? homeFor(user)} replace />
  }

  async function handleSubmit(event) {
    event.preventDefault() // stop the browser from reloading the page
    setError('')
    setIsSending(true)
    try {
      await login(username, password)
    } catch (err) {
      setError(err.message)
      setPassword('')
    } finally {
      setIsSending(false)
    }
  }

  return (
    <main className="mx-auto max-w-sm p-6 pt-16">
      <h1 className="text-2xl font-bold">Login</h1>
      <p className="mt-1 text-stone-600">For the owner, cashier and staff.</p>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <label className="block font-medium">
          Username
          <input
            className={inputStyle}
            value={username}
            onChange={(event) => setUsername(event.target.value)}
            autoComplete="username"
            autoCapitalize="none"
            required
          />
        </label>
        <label className="block font-medium">
          Password
          <input
            className={inputStyle}
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete="current-password"
            required
          />
        </label>

        {error && <p role="alert" className="text-red-700">{error}</p>}

        <button
          disabled={isSending}
          className="w-full rounded-lg bg-orange-700 px-4 py-2 font-medium text-white disabled:opacity-60"
        >
          {isSending ? 'Logging in...' : 'Login'}
        </button>
      </form>

      <Link to="/" className="mt-6 inline-block text-orange-700 underline">
        Back to home
      </Link>
    </main>
  )
}
