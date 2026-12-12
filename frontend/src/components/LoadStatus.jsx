// Shown while a page has no data yet: either "Loading..." or the error.
export default function LoadStatus({ error, onRetry }) {
  if (!error) return <p className="p-6 text-stone-600">Loading...</p>

  return (
    <div className="p-6">
      <p role="alert" className="text-red-700">{error}</p>
      <button
        onClick={onRetry}
        className="mt-3 min-h-11 rounded-lg border border-stone-300 bg-white px-4 font-medium hover:bg-stone-100"
      >
        Try again
      </button>
    </div>
  )
}
