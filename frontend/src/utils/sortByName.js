// Sort by name the way people count: T1, T2, T10 (not T1, T10, T2).
export function sortByName(list) {
  return [...list].sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }))
}
