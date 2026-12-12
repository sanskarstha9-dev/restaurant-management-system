/*
 * One helper for every request to the Django API. Use it like this:
 *
 *   const tables = await api.get('/tables/')
 *   const order = await api.post('/orders/', { table: 1, ... })
 *
 * If the request fails it throws an ApiError, whose message can be shown to
 * the user.
 */

export class ApiError extends Error {
  constructor(message, status, data) {
    super(message)
    this.status = status // e.g. 400, or 0 if the server could not be reached
    this.data = data // everything the server sent, e.g. { code: ['Wrong staff code.'] }
  }
}

// Read one cookie, e.g. getCookie('csrftoken')
function getCookie(name) {
  const cookie = document.cookie.split('; ').find((row) => row.startsWith(`${name}=`))
  return cookie ? decodeURIComponent(cookie.split('=')[1]) : ''
}

// Django needs the CSRF token on every request that changes something.
// If this browser has no token yet, ask Django for one first.
async function getCsrfToken() {
  if (!getCookie('csrftoken')) {
    await fetch('/api/auth/csrf/')
  }
  return getCookie('csrftoken')
}

// Errors can be { detail: '...' } or { field: ['...'] }, and lists can be
// inside each other. This finds the first piece of text.
function findMessage(data) {
  if (typeof data === 'string') return data
  if (data && typeof data === 'object') {
    for (const value of Object.values(data)) {
      const message = findMessage(value)
      if (message) return message
    }
  }
  return ''
}

async function request(method, path, body) {
  const options = { method, headers: {} }
  let response
  try {
    if (method !== 'GET') {
      options.headers['X-CSRFToken'] = await getCsrfToken()
    }
    if (body !== undefined) {
      options.headers['Content-Type'] = 'application/json'
      options.body = JSON.stringify(body)
    }
    response = await fetch(`/api${path}`, options)
  } catch {
    throw new ApiError('Cannot reach the server. Check the Wi-Fi connection.', 0, null)
  }

  // Some answers have no JSON: a delete is empty, and a server crash is HTML.
  const isJson = response.headers.get('Content-Type')?.includes('application/json')
  const data = isJson ? await response.json() : null

  if (!response.ok) {
    const message = findMessage(data) || 'Something went wrong. Please try again.'
    throw new ApiError(message, response.status, data)
  }
  return data
}

export const api = {
  get: (path) => request('GET', path),
  post: (path, body) => request('POST', path, body),
  put: (path, body) => request('PUT', path, body),
  patch: (path, body) => request('PATCH', path, body),
  delete: (path) => request('DELETE', path),
}
