import { useCallback, useEffect, useState } from 'react'
import { api } from './client.js'

/*
 * Loads data from the API when a page opens:
 *
 *   const { data, error, reload } = useApi('/public/menu/')
 *
 * data is null until the first answer arrives. error is '' when all is well.
 */
export function useApi(path) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  const reload = useCallback(() => {
    return api
      .get(path)
      .then((result) => {
        setData(result)
        setError('')
      })
      .catch((err) => setError(err.message))
  }, [path])

  useEffect(() => {
    reload()
  }, [reload])

  return { data, error, reload }
}
