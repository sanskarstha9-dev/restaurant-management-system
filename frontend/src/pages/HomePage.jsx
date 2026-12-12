import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { api } from '../api/client.js'

// A simple start: it loads the restaurant name from Django, which shows that
// the frontend and backend are connected. The full home page comes later.
export default function HomePage() {
  const [profile, setProfile] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api
      .get('/public/profile/')
      .then(setProfile)
      .catch((err) => setError(err.message))
  }, [])

  return (
    <main className="mx-auto max-w-3xl p-6">
      {error && <p className="text-red-700">{error}</p>}
      {!error && !profile && <p className="text-stone-600">Loading...</p>}
      {profile && <h1 className="text-3xl font-bold">{profile.name}</h1>}

      <nav className="mt-6 flex gap-3">
        <Link to="/menu" className="rounded-lg bg-orange-700 px-4 py-2 font-medium text-white">
          View menu
        </Link>
        <Link to="/login" className="rounded-lg border border-stone-300 px-4 py-2 font-medium">
          Login
        </Link>
      </nav>
    </main>
  )
}
