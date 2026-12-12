import { Link, Navigate, useOutletContext, useParams } from 'react-router'

// One table, opened with a staff code. The order itself comes next.
export default function OrderPage() {
  const { tableId } = useParams()
  const { session } = useOutletContext()

  // No code was entered for this table (e.g. the page was refreshed).
  if (session?.tableId !== Number(tableId)) {
    return <Navigate to="/staff" replace />
  }

  return (
    <main className="mx-auto max-w-3xl p-6">
      <Link to="/staff" className="inline-flex min-h-11 items-center text-orange-800 underline">
        Back to tables
      </Link>
      <h1 className="text-2xl font-bold">Order</h1>
      <p className="mt-1 text-stone-600">Opened by {session.staffName}</p>
      <p className="mt-4">This page is not built yet.</p>
    </main>
  )
}
