import { Link } from 'react-router'

// Shown for pages that are not built yet.
export default function PlaceholderPage({ title }) {
  return (
    <main className="mx-auto max-w-3xl p-6">
      <h1 className="text-2xl font-bold">{title}</h1>
      <p className="mt-2 text-stone-600">This page is not built yet.</p>
      <Link to="/" className="mt-4 inline-block text-orange-700 underline">
        Back to home
      </Link>
    </main>
  )
}
