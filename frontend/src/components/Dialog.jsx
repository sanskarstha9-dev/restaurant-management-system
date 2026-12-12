import { useEffect, useId, useRef } from 'react'

/*
 * A popup with a title and a close button. Put the content between the tags.
 * Show it by rendering it, and stop rendering it in onClose.
 *
 * <dialog> is built into the browser: it closes with Escape, keeps the
 * keyboard inside the popup and dims the page behind it.
 */
export default function Dialog({ title, closeLabel = 'Cancel', onClose, children }) {
  const dialogRef = useRef(null)
  const titleId = useId()

  useEffect(() => {
    if (!dialogRef.current.open) dialogRef.current.showModal()
  }, [])

  return (
    <dialog
      ref={dialogRef}
      onClose={onClose}
      aria-labelledby={titleId}
      className="mx-auto mt-24 w-80 max-w-[calc(100%-2rem)] rounded-xl bg-white p-6 backdrop:bg-black/50"
    >
      <h2 id={titleId} className="text-xl font-bold break-words">{title}</h2>
      {children}
      <button
        type="button"
        onClick={() => dialogRef.current.close()}
        className="mt-2 min-h-11 w-full rounded-lg border border-stone-300 font-medium hover:bg-stone-100"
      >
        {closeLabel}
      </button>
    </dialog>
  )
}
