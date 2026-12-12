// Django sends prices as text, e.g. "1220.00". Show them as "Rs. 1,220",
// and only show paisa when there are some: "Rs. 1,220.50".
export function formatMoney(amount) {
  const number = Number(amount)
  const decimals = Number.isInteger(number) ? 0 : 2
  return `Rs. ${number.toLocaleString('en-IN', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  })}`
}
