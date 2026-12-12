import { useRef, useState } from 'react'
import { api } from '../../api/client.js'
import Dialog from '../../components/Dialog.jsx'

// The popup that asks for the personal 4-digit code.
// onSuccess gets { staffName, code }. onClose runs when it is cancelled.
export default function CodeDialog({ tableName, onSuccess, onClose }) {
  const inputRef = useRef(null)
  const [code, setCode] = useState('')
  const [error, setError] = useState('')
  const [isChecking, setIsChecking] = useState(false)

  async function checkCode(enteredCode) {
    setIsChecking(true)
    try {
      const staff = await api.post('/staff/check-code/', { code: enteredCode })
      onSuccess({ staffName: staff.name, code: enteredCode })
    } catch (err) {
      setError(err.message)
      setCode('')
      setIsChecking(false)
      inputRef.current?.focus()
    }
  }

  function handleChange(event) {
    if (isChecking) return
    const digits = event.target.value.replace(/[^0-9]/g, '').slice(0, 4)
    setCode(digits)
    setError('')
    if (digits.length === 4) checkCode(digits) // no need to press a button
  }

  return (
    <Dialog title={tableName} onClose={onClose}>
      <label className="mt-3 block">
        Enter your 4-digit code
        {/* "one-time-code" stops the browser from filling in the login password */}
        <input
          ref={inputRef}
          type="password"
          inputMode="numeric"
          autoComplete="one-time-code"
          value={code}
          onChange={handleChange}
          className="mt-2 h-14 w-full rounded-lg border border-stone-300 text-center text-3xl tracking-[0.5em]"
        />
      </label>
      {/* Keeps its height when empty, so the popup does not jump */}
      <p role="alert" className="mt-2 min-h-6 text-red-700">{error}</p>
    </Dialog>
  )
}
