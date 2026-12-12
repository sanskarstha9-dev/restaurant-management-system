import { Navigate, Outlet, useLocation } from 'react-router'
import { homeFor, useAuth } from './auth.js'

/*
 * Put this around pages that need a login. "roles" says who may open them.
 *
 * This only decides which page to show. The real security is in Django,
 * which checks the role again on every request.
 */
export default function ProtectedRoute({ roles }) {
  const { user, status, checkLogin } = useAuth()
  const location = useLocation()

  if (status === 'loading') {
    return <p className="p-6 text-stone-600">Loading...</p>
  }

  if (status === 'error') {
    return (
      <div className="p-6">
        <p className="text-red-700">Cannot reach the server.</p>
        <button onClick={checkLogin} className="mt-3 rounded-lg border border-stone-300 px-4 py-2 font-medium">
          Try again
        </button>
      </div>
    )
  }

  if (!user) {
    // Remember the page they wanted, so login can send them back to it.
    return <Navigate to="/login" replace state={{ from: location.pathname }} />
  }

  if (!roles.includes(user.role)) {
    return <Navigate to={homeFor(user)} replace />
  }

  return <Outlet /> // the page itself
}
