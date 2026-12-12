import { useCallback, useEffect, useRef, useState } from 'react'
import { api } from './client.js'

/*
 * Loads data from the API when a page opens:
 *
 *   const { data, error, reload } = useApi('/public/menu/')
 *
 * data is null until the first answer arrives. error is '' when all is well.
 *
 * For live screens, give a number of seconds to load it again and again:
 *
 *   useApi('/tables/', { refreshSeconds: 4 })
 *
 * If one refresh fails, the old data stays on the screen and error is set.
 */
export function useApi(path, { refreshSeconds = 0 } = {}) {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const lastRequest = useRef(0)

  const reload = useCallback(() => {
    // Number each request, and only use the answer of the newest one. A slow
    // old answer must not replace newer data.
    const thisRequest = ++lastRequest.current
    const isNewest = () => thisRequest === lastRequest.current
    return api
      .get(path)
      .then((result) => {
        if (!isNewest()) return
        setData(result)
        setError('')
      })
      .catch((err) => {
        if (isNewest()) setError(err.message)
      })
  }, [path])

  useEffect(() => {
    reload()
    if (!refreshSeconds) return
    const timer = setInterval(reload, refreshSeconds * 1000)
    return () => clearInterval(timer) // stop when the page is closed
  }, [reload, refreshSeconds])

  return { data, error, reload }
}
