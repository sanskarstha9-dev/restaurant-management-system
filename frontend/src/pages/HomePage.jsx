import { Link } from 'react-router'
import { useApi } from '../api/useApi.js'
import LoadStatus from '../components/LoadStatus.jsx'

// One line of the details list. Shows nothing if the owner left it empty.
function Detail({ label, children }) {
  if (!children) return null
  return (
    <div className="py-4 sm:flex">
      <dt className="text-sm text-stone-600 sm:w-40 sm:text-base">{label}</dt>
      <dd className="font-medium break-words">{children}</dd>
    </div>
  )
}

// The public home page. Everything on it comes from the restaurant profile,
// which the owner can edit.
export default function HomePage() {
  const { data: profile, error, reload } = useApi('/public/profile/')

  if (!profile) return <LoadStatus error={error} onRetry={reload} />

  return (
    <>
      <header className="bg-orange-800 text-white">
        <div className="mx-auto max-w-3xl px-6 pt-16 pb-12">
          <h1 className="text-4xl font-bold text-balance sm:text-5xl">{profile.name}</h1>
          {profile.about && (
            <p className="mt-4 max-w-prose text-lg whitespace-pre-line text-orange-50">{profile.about}</p>
          )}
          <Link
            to="/menu"
            className="mt-8 inline-flex min-h-12 items-center rounded-lg bg-white px-6 text-lg font-semibold text-orange-900 hover:bg-orange-100"
          >
            View menu
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-6 py-6">
        <dl className="divide-y divide-stone-200">
          <Detail label="Opening hours">{profile.opening_hours}</Detail>
          <Detail label="Address">{profile.address}</Detail>
          <Detail label="Phone">
            {profile.phone && (
              <a href={`tel:${profile.phone}`} className="text-orange-800 underline">
                {profile.phone}
              </a>
            )}
          </Detail>
          <Detail label="Email">
            {profile.email && (
              <a href={`mailto:${profile.email}`} className="text-orange-800 underline">
                {profile.email}
              </a>
            )}
          </Detail>
        </dl>

        <Link to="/login" className="mt-6 inline-flex min-h-11 items-center text-stone-600 underline">
          Staff login
        </Link>
      </main>
    </>
  )
}
