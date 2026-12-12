import { useState } from 'react'
import { Outlet } from 'react-router'

/*
 * Wraps the staff pages and remembers which staff member opened which table:
 *
 *   session = { tableId: 3, tableName: 'T3', staffName: 'Ram', code: '1234' }
 *
 * Django needs the code again for every order action, so we keep it while that
 * table is open. It is only kept in React's memory, never saved in the
 * browser, so refreshing the page forgets it and the code is asked again.
 */
export default function StaffArea() {
  const [session, setSession] = useState(null)
  return <Outlet context={{ session, setSession }} />
}
