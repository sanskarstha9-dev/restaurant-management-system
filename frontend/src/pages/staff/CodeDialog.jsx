import { useEffect, useRef, useState } from 'react'
import { api } from '../../api/client.js'

/*
 * The popup that asks for the personal 4-digit code.
 * onSuccess gets { staffName, code }. onClose runs when it is cancelled.
 *
 * <dialog> is built into the browser: it closes with Escape, keeps the
 * keyboard inside the popup and dims the page behind it.
 */
export default function CodeDialog({ tableName, onSuccess, onClose }) {
  const dialogRef = useRef(null)
  const inputRef = useRef(null)
  const [code, setCode] = useState('')
  const [error, setError] = useState('')
  const [isChecking, setIsChecking] = useState(false)

  useEffect(() => {
    if (!dialogRef.current.open) dialogRef.current.showModal()
  }, [])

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
    <dialog
      ref={dialogRef}
      onClose={onClose}
      aria-labelledby="code-title"
      className="mx-auto mt-24 w-80 max-w-[calc(100%-2rem)] rounded-xl bg-white p-6 backdrop:bg-black/50"
    >
      <h2 id="code-title" className="text-xl font-bold">{tableName}</h2>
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
      <button
        type="button"
        onClick={() => dialogRef.current.close()}
        className="mt-2 min-h-11 w-full rounded-lg border border-stone-300 font-medium hover:bg-stone-100"
      >
        Cancel
      </button>
    </dialog>
  )
}
