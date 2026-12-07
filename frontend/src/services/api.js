// Talking to the Flask API.
// WHAT: `session` remembers who is logged in; `api()` calls the backend; `download()` saves protected files.
// WHY : one place for the token + error handling, so pages stay short.
// HOW : the token from login is saved in localStorage and sent as `Authorization: Bearer <token>`.
export const session = {
  get token() { return localStorage.getItem('token') },
  get role() { return localStorage.getItem('role') },
  get name() { return localStorage.getItem('name') },
  // Save login details after a successful login.
  set({ token, role, name }) {
    localStorage.setItem('token', token)
    localStorage.setItem('role', role)
    localStorage.setItem('name', name || '')
  },
  // Forget the login (used by logout).
  clear() { localStorage.clear() },
}

// Call the Flask API. Adds the token, sends/receives JSON,
// and throws an Error with the server's message if the status is not 2xx.
export async function api(path, { method = 'GET', body } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (session.token) headers.Authorization = `Bearer ${session.token}`
  const res = await fetch(`/api${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })
  let data = null
  try { data = await res.json() } catch { /* no body */ }
  // 401 while logged in = the token expired or is invalid -> forget it and ask to log in again.
  // (A wrong password on the login page is also 401, so that call is left alone.)
  if (res.status === 401 && session.token && path !== '/auth/login') {
    session.clear()
    window.location.assign('/login')
  }
  if (!res.ok) {
    const err = new Error((data && data.error) || `Request failed (${res.status})`)
    err.status = res.status
    throw err
  }
  return data
}

// Download a protected file (sends the token, unlike a plain link).
// Download a protected file: fetch it WITH the token, then save it via a temporary link
// (a plain link would not send the token and the server would refuse it).
export async function download(url, filename) {
  const res = await fetch(url, { headers: { Authorization: `Bearer ${session.token}` } })
  if (!res.ok) throw new Error('Download failed')
  const a = document.createElement('a')
  a.href = URL.createObjectURL(await res.blob())
  a.download = filename
  a.click()
  URL.revokeObjectURL(a.href)
}
