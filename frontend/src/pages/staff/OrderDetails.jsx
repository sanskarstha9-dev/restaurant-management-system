import { formatMoney } from '../../utils/money.js'

function OrderLine({ item }) {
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
    </li>
  )
}

// The open order of a table: what was already sent to the kitchen and bar.
export default function OrderDetails({ order }) {
  return (
    <>
      <p className="mt-1 text-stone-600">
        Order #{order.id}, {order.guest_count} {order.guest_count === 1 ? 'guest' : 'guests'}, opened by{' '}
        {order.opened_by}
      </p>
      <ul className="mt-4 divide-y divide-stone-200 border-y border-stone-200">
        {order.items.map((item) => (
          <OrderLine key={item.id} item={item} />
        ))}
      </ul>
      <p className="mt-4 flex justify-between text-lg font-bold">
        <span>Total before VAT</span>
        <span>{formatMoney(order.subtotal)}</span>
      </p>
    </>
  )
}
