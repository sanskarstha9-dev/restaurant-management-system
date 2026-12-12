import { useState } from 'react'
import { api } from '../../api/client.js'
import { useApi } from '../../api/useApi.js'
import LoadStatus from '../../components/LoadStatus.jsx'
import QuantityButtons from '../../components/QuantityButtons.jsx'
import { formatMoney } from '../../utils/money.js'
import MenuPicker from './MenuPicker.jsx'

const primaryButton =
  'min-h-12 rounded-lg bg-orange-700 px-6 text-lg font-semibold text-white hover:bg-orange-800 disabled:opacity-50'

/*
 * Picking items and sending them to the kitchen and bar, in two steps:
 *   1. pick from the menu   2. check the list, add notes, send
 *
 * The cart is a list of lines: { menuItem: 5, name, price, quantity, note }.
 * It is kept by OrderPage. Nothing is saved in Django until "Send".
 *
 * With an order the items are added to it. Without one a new order is opened,
 * which also needs the number of guests.
 */
export default function NewItems({ session, order, cart, setCart, onSent }) {
  const { data: categories, error: menuError, reload: reloadMenu } = useApi('/public/menu/')
  const [isReviewing, setIsReviewing] = useState(false)
  const [guestCount, setGuestCount] = useState('')
  const [error, setError] = useState('')
  const [isSending, setIsSending] = useState(false)

  if (!categories) return <LoadStatus error={menuError} onRetry={reloadMenu} />

  const availableIds = categories.flatMap((category) => category.items.map((item) => item.id))
  const itemCount = cart.reduce((sum, line) => sum + line.quantity, 0)
  const total = cart.reduce((sum, line) => sum + line.quantity * Number(line.price), 0)

  function changeLine(menuItem, changes) {
    setCart(cart.map((line) => (line.menuItem === menuItem ? { ...line, ...changes } : line)))
  }

  function removeLine(menuItem) {
    setCart(cart.filter((line) => line.menuItem !== menuItem))
    if (cart.length === 1) setIsReviewing(false) // that was the last one
  }

  function handleQuantityChange(item, quantity) {
    if (quantity === 0) {
      removeLine(item.id)
    } else if (cart.some((line) => line.menuItem === item.id)) {
      changeLine(item.id, { quantity })
    } else {
      setCart([...cart, { menuItem: item.id, name: item.name, price: item.price, quantity, note: '' }])
    }
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setIsSending(true)
    const items = cart.map((line) => ({
      menu_item: line.menuItem,
      quantity: line.quantity,
      note: line.note,
    }))
    try {
      if (order) {
        await api.post(`/orders/${order.id}/add-items/`, { code: session.code, items })
      } else {
        await api.post('/orders/', {
          code: session.code,
          table: session.tableId,
          guest_count: Number(guestCount),
          items,
        })
      }
      await onSent()
    } catch (err) {
      // With no answer we cannot know if Django saved it, so warn about sending twice.
      setError(err.status === 0 ? `${err.message} Check the order before you send it again.` : err.message)
      reloadMenu() // maybe an item just ran out
      setIsSending(false)
    }
  }

  if (!isReviewing) {
    return (
      <>
        <MenuPicker categories={categories} cart={cart} onQuantityChange={handleQuantityChange} />
        {/* Always visible at the bottom of the screen */}
        <div className="sticky bottom-0 -mx-6 mt-4 flex items-center justify-between gap-4 border-t border-stone-200 bg-white px-6 py-3">
          <p className="font-medium">
            {itemCount} {itemCount === 1 ? 'item' : 'items'}, {formatMoney(total)}
          </p>
          <button
            type="button"
            disabled={cart.length === 0}
            onClick={() => setIsReviewing(true)}
            className={primaryButton}
          >
            Review
          </button>
        </div>
      </>
    )
  }

  return (
    <form onSubmit={handleSubmit} className="mt-4">
      <button
        type="button"
        onClick={() => setIsReviewing(false)}
        className="min-h-11 text-orange-800 underline"
      >
        Back to menu
      </button>

      <ul className="divide-y divide-stone-200">
        {cart.map((line) => (
          <li key={line.menuItem} className="py-4">
            <div className="flex items-center justify-between gap-3">
              <div className="min-w-0">
                <p className="font-medium break-words">{line.name}</p>
                <p className="text-sm text-stone-600">{formatMoney(line.quantity * Number(line.price))}</p>
              </div>
              <QuantityButtons
                name={line.name}
                quantity={line.quantity}
                onChange={(quantity) =>
                  quantity === 0 ? removeLine(line.menuItem) : changeLine(line.menuItem, { quantity })
                }
              />
            </div>
            {!availableIds.includes(line.menuItem) && (
              <p className="mt-1 text-red-700">This item has run out. Please remove it.</p>
            )}
            <input
              aria-label={`Note for ${line.name}`}
              placeholder="Note, e.g. less spicy"
              maxLength={200}
              value={line.note}
              onChange={(event) => changeLine(line.menuItem, { note: event.target.value })}
              className="mt-2 h-11 w-full rounded-lg border border-stone-300 bg-white px-3"
            />
          </li>
        ))}
      </ul>

      <div className="border-t border-stone-300 pt-4">
        {!order && (
          <label className="mb-4 flex items-center justify-between gap-4 font-medium">
            Number of guests
            <input
              type="number"
              inputMode="numeric"
              min="1"
              max="500"
              required
              value={guestCount}
              onChange={(event) => setGuestCount(event.target.value)}
              className="h-11 w-24 rounded-lg border border-stone-300 bg-white px-3 text-center text-lg"
            />
          </label>
        )}
        <p className="flex justify-between text-lg font-bold">
          <span>{order ? 'New items before VAT' : 'Total before VAT'}</span>
          <span>{formatMoney(total)}</span>
        </p>
        {error && <p role="alert" className="mt-3 text-red-700">{error}</p>}
        <button disabled={isSending} className={`${primaryButton} mt-4 w-full`}>
          {isSending ? 'Sending...' : 'Send to kitchen and bar'}
        </button>
      </div>
    </form>
  )
}
