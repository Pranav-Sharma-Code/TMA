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

// Wait for a background (Celery) job: ask `path` every 2 seconds until the job
// is no longer "pending", then return the final reply ({status: 'done' | 'failed', ...}).
// Gives up after about a minute - a job that never starts means no Celery worker is running.
export async function waitForJob(path) {
  for (let i = 0; i < 30; i++) {
    await new Promise(resolve => setTimeout(resolve, 2000))
    const reply = await api(path)
    if (reply.status !== 'pending') return reply
  }
  throw new Error('This is taking too long - is the Celery worker running?')
}

// Fetch a protected file WITH the token (a plain link would not send it,
// so the server would refuse it).
async function fetchProtected(url) {
  const res = await fetch(url, { headers: { Authorization: `Bearer ${session.token}` } })
  if (!res.ok) throw new Error('Could not load the file')
  return res
}

// Save a protected file to the user's Downloads.
export async function download(url, filename) {
  const res = await fetchProtected(url)
  const a = document.createElement('a')
  a.href = URL.createObjectURL(await res.blob())
  a.download = filename
  a.click()
  URL.revokeObjectURL(a.href)
}

// Read a protected file as text (used to show the monthly report on the page).
export async function fetchText(url) {
  const res = await fetchProtected(url)
  return res.text()
}
