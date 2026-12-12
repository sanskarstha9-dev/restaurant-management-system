import { useState } from 'react'
import QuantityButtons from '../../components/QuantityButtons.jsx'
import { formatMoney } from '../../utils/money.js'

// Step 1 of an order: pick items, one category at a time.
export default function MenuPicker({ categories, cart, onQuantityChange }) {
  const [chosenId, setChosenId] = useState(null)
  // If nothing is chosen yet (or it was hidden meanwhile), show the first one.
  const category = categories.find((c) => c.id === chosenId) ?? categories[0]

  if (!category) return <p className="mt-4">No menu items are available right now.</p>

  return (
    <>
      <ul className="mt-4 flex flex-wrap gap-2">
        {categories.map((c) => (
          <li key={c.id}>
            <button
              type="button"
              aria-pressed={c === category}
              onClick={() => setChosenId(c.id)}
              className={`min-h-11 rounded-full border px-4 font-medium ${
                c === category
                  ? 'border-stone-900 bg-stone-900 text-white'
                  : 'border-stone-300 bg-white hover:bg-stone-100'
              }`}
            >
              {c.name}
            </button>
          </li>
        ))}
      </ul>

      <ul className="mt-4 divide-y divide-stone-200">
        {category.items.map((item) => {
          const line = cart.find((l) => l.menuItem === item.id)
          return (
            <li key={item.id} className="flex items-center justify-between gap-3 py-3">
              <div className="min-w-0">
                <p className="font-medium break-words">{item.name}</p>
                <p className="text-sm text-stone-600">{formatMoney(item.price)}</p>
              </div>
              <QuantityButtons
                name={item.name}
                quantity={line?.quantity ?? 0}
                onChange={(quantity) => onQuantityChange(item, quantity)}
              />
            </li>
          )
        })}
      </ul>
    </>
  )
}
