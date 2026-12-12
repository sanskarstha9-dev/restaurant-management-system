import { useState } from 'react'
import { formatMoney } from '../../utils/money.js'
import CancelItemDialog from './CancelItemDialog.jsx'
import MoveTableDialog from './MoveTableDialog.jsx'

function OrderLine({ item, onCancel }) {
  const isCancelled = item.status === 'CANCELLED'
  return (
    <li className="py-3">
      <div className={`flex justify-between gap-4 ${isCancelled ? 'text-stone-500 line-through' : ''}`}>
        <p className="min-w-0 font-medium break-words">
          {item.quantity} x {item.name}
        </p>
        <p className="whitespace-nowrap tabular-nums">{formatMoney(item.line_total)}</p>
      </div>
      {item.note && <p className="text-sm text-stone-600">{item.note}</p>}
      {isCancelled && <p className="text-sm text-stone-600">Cancelled</p>}
      {item.status === 'CANCEL_REQUESTED' && (
        <p className="text-sm font-medium text-amber-800">Waiting for the cashier to approve the cancel</p>
      )}
      {item.status === 'ACTIVE' && (
        <button
          type="button"
          aria-label={`Cancel ${item.name}`}
          onClick={onCancel}
          className="min-h-11 text-sm text-red-700 underline"
        >
          Cancel item
        </button>
      )}
    </li>
  )
}

/*
 * The open order of a table: what was already sent to the kitchen and bar,
 * with buttons to change it.
 * onChanged(message) runs after a cancel request, onMoved(table) after a move.
 */
export default function OrderDetails({ order, code, onAddItems, onChanged, onMoved }) {
  const [itemToCancel, setItemToCancel] = useState(null)
  const [isMoving, setIsMoving] = useState(false)

  function handleCancelRequested() {
    setItemToCancel(null)
    onChanged('Cancel request sent to the cashier.')
  }

  return (
    <>
      <p className="mt-1 text-stone-600">
        Order #{order.id}, {order.guest_count} {order.guest_count === 1 ? 'guest' : 'guests'}, opened by{' '}
        {order.opened_by}
      </p>

      <div className="mt-4 flex gap-3">
        <button
          type="button"
          onClick={onAddItems}
          className="min-h-12 flex-1 rounded-lg bg-orange-700 px-4 font-semibold text-white hover:bg-orange-800"
        >
          Add items
        </button>
        <button
          type="button"
          onClick={() => setIsMoving(true)}
          className="min-h-12 flex-1 rounded-lg border border-stone-300 bg-white px-4 font-semibold hover:bg-stone-100"
        >
          Move table
        </button>
      </div>

      <ul className="mt-4 divide-y divide-stone-200 border-y border-stone-200">
        {order.items.map((item) => (
          <OrderLine key={item.id} item={item} onCancel={() => setItemToCancel(item)} />
        ))}
      </ul>
      <p className="mt-4 flex justify-between text-lg font-bold">
        <span>Total before VAT</span>
        <span>{formatMoney(order.subtotal)}</span>
      </p>

      {itemToCancel && (
        <CancelItemDialog
          item={itemToCancel}
          code={code}
          onDone={handleCancelRequested}
          onClose={() => setItemToCancel(null)}
        />
      )}
      {isMoving && (
        <MoveTableDialog order={order} code={code} onMoved={onMoved} onClose={() => setIsMoving(false)} />
      )}
    </>
  )
}
