import { useState } from 'react'
import { Link, Navigate, useNavigate, useOutletContext, useParams } from 'react-router'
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

// A free table shows the menu to start an order. An occupied table shows its
// order, and "Add items" opens the menu again.
function TableOrder({ session }) {
  const { data: orders, error, reload } = useApi(`/orders/?status=OPEN&table=${session.tableId}`, {
    refreshSeconds: 4,
  })
  const [cart, setCart] = useState([])
  const [isAdding, setIsAdding] = useState(false)
  const [message, setMessage] = useState('')
  const navigate = useNavigate()

  if (!orders) return <LoadStatus error={error} onRetry={reload} />

  const order = orders[0] // a table has at most one open order

  // Also keep showing the menu when the cart has items: if somebody else opens
  // this table meanwhile, the picked items are not lost but added to that order.
  const showMenu = !order || isAdding || cart.length > 0

  async function handleSent() {
    await reload() // get the order first, so the menu does not flash up again
    setCart([])
    setIsAdding(false)
    setMessage('Sent to the kitchen and bar.')
  }

  function handleAddItems() {
    setMessage('')
    setIsAdding(true)
  }

  function handleChanged(newMessage) {
    setMessage(newMessage)
    reload()
  }

  function handleMoved(newTable) {
    navigate('/staff', { state: { message: `${session.tableName} moved to ${newTable.name}.` } })
  }

  // True if there is nothing to lose, or they agree to lose it.
  function canLeaveCart() {
    return cart.length === 0 || window.confirm('Leave without sending these items?')
  }

  function handleBackToTables(event) {
    if (!canLeaveCart()) event.preventDefault()
  }

  function handleBackToOrder() {
    if (!canLeaveCart()) return
    setCart([])
    setIsAdding(false)
  }

  return (
    <main className="mx-auto max-w-3xl px-6 pt-4 pb-6">
      <Link
        to="/staff"
        onClick={handleBackToTables}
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

      {showMenu ? (
        <>
          {order && (
            <p className="mt-1 text-stone-600">
              Adding to order #{order.id}.{' '}
              <button type="button" onClick={handleBackToOrder} className="min-h-11 text-orange-800 underline">
                Back to order
              </button>
            </p>
          )}
          <NewItems session={session} order={order} cart={cart} setCart={setCart} onSent={handleSent} />
        </>
      ) : (
        <OrderDetails
          order={order}
          code={session.code}
          onAddItems={handleAddItems}
          onChanged={handleChanged}
          onMoved={handleMoved}
        />
      )}
    </main>
  )
}
