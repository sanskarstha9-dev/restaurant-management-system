const buttonStyle =
  'size-11 shrink-0 rounded-lg border border-stone-300 bg-white text-xl font-bold hover:bg-stone-100 disabled:opacity-40'

// Minus and plus buttons with the number between them. "name" is read out by
// screen readers, e.g. "One more Coke".
export default function QuantityButtons({ name, quantity, onChange }) {
  return (
    <div className="flex items-center">
      <button
        type="button"
        aria-label={`One less ${name}`}
        disabled={quantity === 0}
        onClick={() => onChange(quantity - 1)}
        className={buttonStyle}
      >
        −
      </button>
      <span className="w-10 text-center text-lg font-medium tabular-nums">{quantity}</span>
      <button
        type="button"
        aria-label={`One more ${name}`}
        disabled={quantity === 100}
        onClick={() => onChange(quantity + 1)}
        className={buttonStyle}
      >
        +
      </button>
    </div>
  )
}
