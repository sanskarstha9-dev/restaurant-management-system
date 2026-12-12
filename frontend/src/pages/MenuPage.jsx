import { Link } from 'react-router'
import { useApi } from '../api/useApi.js'
import LoadStatus from '../components/LoadStatus.jsx'
import { formatMoney } from '../utils/money.js'

// The read-only menu that customers open with the QR code.
// Django only sends items that are available right now.
export default function MenuPage() {
  const { data: categories, error, reload } = useApi('/public/menu/')

  if (!categories) return <LoadStatus error={error} onRetry={reload} />

  return (
    <>
      <header className="mx-auto flex max-w-3xl items-center justify-between px-6 pt-6 pb-2">
        <h1 className="text-3xl font-bold">Menu</h1>
        <Link to="/" className="inline-flex min-h-11 items-center text-orange-800 underline">
          Home
        </Link>
      </header>

      {categories.length === 0 && (
        <p className="mx-auto max-w-3xl px-6 text-stone-600">The menu is empty right now. Please ask our staff.</p>
      )}

      {/* Stays at the top while scrolling. Tapping a name jumps to that category. */}
      {categories.length > 1 && (
        <nav aria-label="Menu categories" className="sticky top-0 border-b border-stone-200 bg-stone-50">
          <ul className="mx-auto flex max-w-3xl gap-2 overflow-x-auto px-6 py-2">
            {categories.map((category) => (
              <li key={category.id}>
                <a
                  href={`#category-${category.id}`}
                  className="inline-flex min-h-11 items-center rounded-full border border-stone-300 bg-white px-4 font-medium whitespace-nowrap hover:bg-stone-100"
                >
                  {category.name}
                </a>
              </li>
            ))}
          </ul>
        </nav>
      )}

      <main className="mx-auto max-w-3xl px-6 pb-16">
        {categories.map((category) => (
          // scroll-mt leaves room for the bar above when we jump here
          <section key={category.id} id={`category-${category.id}`} className="scroll-mt-16 pt-8">
            <h2 className="text-xl font-bold text-orange-800">{category.name}</h2>
            <ul className="mt-2 divide-y divide-stone-200">
              {category.items.map((item) => (
                <li key={item.id} className="flex justify-between gap-4 py-3">
                  <div className="min-w-0">
                    <p className="font-medium break-words">{item.name}</p>
                    {item.description && <p className="text-sm text-stone-600">{item.description}</p>}
                  </div>
                  <p className="font-medium whitespace-nowrap tabular-nums">{formatMoney(item.price)}</p>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </main>
    </>
  )
}
