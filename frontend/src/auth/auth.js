import { createContext, useContext } from 'react'

export const AuthContext = createContext(null)

// Use this in any component: const { user, login, logout } = useAuth()
export function useAuth() {
  return useContext(AuthContext)
}

// Where each role goes after login.
const HOME_FOR_ROLE = {
  OWNER: '/owner',
  CASHIER: '/cashier',
  STAFF: '/staff',
}

export function homeFor(user) {
  return HOME_FOR_ROLE[user.role] ?? '/'
}
