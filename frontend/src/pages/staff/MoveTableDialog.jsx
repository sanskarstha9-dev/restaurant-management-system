import { useState } from 'react'
import { api } from '../../api/client.js'
import { useApi } from '../../api/useApi.js'
import Dialog from '../../components/Dialog.jsx'
import LoadStatus from '../../components/LoadStatus.jsx'
import { sortByName } from '../../utils/sortByName.js'

// Move the order to another table. Only free tables are shown.
export default function MoveTableDialog({ order, code, onMoved, onClose }) {
  const { data: tables, error: tablesError, reload } = useApi('/tables/')
  const [error, setError] = useState('')
  const [isMoving, setIsMoving] = useState(false)

  const freeTables = sortByName((tables ?? []).filter((table) => !table.is_occupied))

  async function moveTo(table) {
    setError('')
    setIsMoving(true)
    try {
      await api.post(`/orders/${order.id}/move-table/`, { code, table: table.id })
      onMoved(table)
    } catch (err) {
      setError(err.message)
      setIsMoving(false)
      reload() // maybe somebody just took that table
    }
  }

  return (
    <Dialog title={`Move ${order.table_name} to`} onClose={onClose}>
      {!tables && <LoadStatus error={tablesError} onRetry={reload} />}
      {tables && freeTables.length === 0 && <p className="mt-3">All other tables are occupied.</p>}
      <ul className="mt-3 grid max-h-72 grid-cols-3 gap-2 overflow-y-auto">
        {freeTables.map((table) => (
          <li key={table.id}>
            <button
              type="button"
              disabled={isMoving}
              onClick={() => moveTo(table)}
              className="min-h-12 w-full rounded-lg border border-stone-300 px-2 font-medium break-words hover:bg-stone-100 disabled:opacity-50"
            >
              {table.name}
            </button>
          </li>
        ))}
      </ul>
      {error && <p role="alert" className="mt-3 text-red-700">{error}</p>}
    </Dialog>
  )
}
