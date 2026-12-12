import { useState } from 'react'
import { api } from '../../api/client.js'
import Dialog from '../../components/Dialog.jsx'

// Staff cannot remove an item that was already sent. They ask, with a reason,
// and the cashier or owner approves or rejects it.
export default function CancelItemDialog({ item, code, onDone, onClose }) {
  const [reason, setReason] = useState('')
  const [error, setError] = useState('')
  const [isSending, setIsSending] = useState(false)

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setIsSending(true)
    try {
      await api.post(`/order-items/${item.id}/request-cancel/`, { code, reason })
      onDone()
    } catch (err) {
      setError(err.message)
      setIsSending(false)
    }
  }

  return (
    <Dialog title={`Cancel ${item.quantity} x ${item.name}?`} closeLabel="Keep item" onClose={onClose}>
      <form onSubmit={handleSubmit} className="mt-3">
        <label className="block">
          Reason
          <input
            required
            maxLength={200}
            placeholder="e.g. ordered by mistake"
            value={reason}
            onChange={(event) => setReason(event.target.value)}
            className="mt-1 h-11 w-full rounded-lg border border-stone-300 px-3"
          />
        </label>
        <p className="mt-2 text-sm text-stone-600">The cashier or owner has to approve this.</p>
        {error && <p role="alert" className="mt-2 text-red-700">{error}</p>}
        <button
          disabled={isSending}
          className="mt-4 min-h-11 w-full rounded-lg bg-red-700 font-medium text-white hover:bg-red-800 disabled:opacity-50"
        >
          {isSending ? 'Sending...' : 'Ask to cancel'}
        </button>
      </form>
    </Dialog>
  )
}
