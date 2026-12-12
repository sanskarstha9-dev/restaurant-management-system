import { useState } from 'react'
import { Link, Navigate, useOutletContext, useParams } from 'react-router'
import { useApi } from '../../api/useApi.js'
import LoadStatus from '../../components/LoadStatus.jsx'
import NewItems from './NewItems.jsx'
import OrderDetails from './OrderDetails.jsx'

// One table, opened with a staff code.
export default function OrderPage() {
  const { tableId } = useParams()
  const { session } = useOutletContext()

  // No code was entered for this table (e.g. the page was refreshed).
  if (session?.tableId !== Number(tableId)) {
    return <Navigate to="/staff" replace />
  }
  return <TableOrder session={session} />
}

// A free table shows the menu to start an order. An occupied table shows its order.
function TableOrder({ session }) {
  const { data: orders, error, reload } = useApi(`/orders/?status=OPEN&table=${session.tableId}`, {
    refreshSeconds: 4,
  })
  const [cart, setCart] = useState([])
  const [message, setMessage] = useState('')

  if (!orders) return <LoadStatus error={error} onRetry={reload} />

  const order = orders[0] // a table has at most one open order

  async function handleSent() {
    await reload() // get the order first, so the menu does not flash up again
    setCart([])
    setMessage('Sent to the kitchen and bar.')
  }

  function handleBack(event) {
    if (cart.length > 0 && !window.confirm('Leave without sending these items?')) {
      event.preventDefault()
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-6 pt-4 pb-6">
      <Link
        to="/staff"
        onClick={handleBack}
        className="inline-flex min-h-11 items-center text-orange-800 underline"
      >
        Back to tables
      </Link>
      <div className="flex items-baseline justify-between gap-4">
        <h1 className="text-2xl font-bold">{session.tableName}</h1>
        <p className="text-stone-600">{session.staffName}</p>
      </div>
      {error && (
        <p role="alert" className="mt-3 rounded-lg bg-red-100 p-3 text-red-900">
          {error} This page may be out of date.
        </p>
      )}
      {message && (
        <p role="status" className="mt-3 rounded-lg bg-green-100 p-3 text-green-900">{message}</p>
      )}

      {order ? (
        <OrderDetails order={order} />
      ) : (
        <NewItems session={session} cart={cart} setCart={setCart} onSent={handleSent} />
      )}
    </main>
  )
}
