import { useEffect, useState } from 'react'
import { useLocation, useNavigate, useOutletContext } from 'react-router'
import { useApi } from '../../api/useApi.js'
import LoadStatus from '../../components/LoadStatus.jsx'
import { sortByName } from '../../utils/sortByName.js'
import CodeDialog from './CodeDialog.jsx'

function TableButton({ table, onClick }) {
  const colors = table.is_occupied
    ? 'border-orange-700 bg-orange-700 text-white hover:bg-orange-800'
    : 'border-stone-300 bg-white hover:bg-stone-100'

  return (
    <button onClick={onClick} className={`min-h-28 w-full rounded-xl border-2 p-3 text-left ${colors}`}>
      <span className="block text-xl font-bold break-words">{table.name}</span>
      <span className="block font-medium">{table.is_occupied ? 'Occupied' : 'Free'}</span>
      <span className="block text-sm">{table.capacity} seats</span>
    </button>
  )
}

// The first screen for staff. Tapping a table asks for the personal code.
export default function TablesPage() {
  const { setSession } = useOutletContext()
  const { data: tables, error, reload } = useApi('/tables/', { refreshSeconds: 4 })
  const [tappedTable, setTappedTable] = useState(null)
  const navigate = useNavigate()
  const message = useLocation().state?.message // e.g. after moving a table

  // Back on this screen: forget the last code, so the next person who taps a
  // table has to enter their own.
  useEffect(() => {
    setSession(null)
  }, [setSession])

  if (!tables) return <LoadStatus error={error} onRetry={reload} />

  function openTable({ staffName, code }) {
    setSession({ tableId: tappedTable.id, tableName: tappedTable.name, staffName, code })
    navigate(`/staff/tables/${tappedTable.id}`)
  }

  const occupied = tables.filter((table) => table.is_occupied).length

  return (
    <main className="mx-auto max-w-5xl p-6">
      <h1 className="text-2xl font-bold">Tables</h1>
      <p className="mt-1 text-stone-600">
        {tables.length - occupied} free, {occupied} occupied
      </p>
      {error && (
        <p role="alert" className="mt-3 rounded-lg bg-red-100 p-3 text-red-900">
          {error} This list may be out of date.
        </p>
      )}
      {message && (
        <p role="status" className="mt-3 rounded-lg bg-green-100 p-3 text-green-900">{message}</p>
      )}
      {tables.length === 0 && (
        <p className="mt-6">There are no tables yet. The owner or cashier can add them.</p>
      )}

      <ul className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
        {sortByName(tables).map((table) => (
          <li key={table.id}>
            <TableButton table={table} onClick={() => setTappedTable(table)} />
          </li>
        ))}
      </ul>

      {tappedTable && (
        <CodeDialog
          tableName={tappedTable.name}
          onSuccess={openTable}
          onClose={() => setTappedTable(null)}
        />
      )}
    </main>
  )
}
