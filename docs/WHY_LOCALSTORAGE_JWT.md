# Why We Chose These Things (Easy Guide)

This project makes a lot of small design decisions. Each one below is
explained the same way: **what it is**, **why we picked it over the other
option**, and **where to see it in the code**. Good to read before a viva -
examiners often ask "why did you use X and not Y?".

## 1. Why a JWT token instead of a server-side session
- **What it is**: after login, the server used to remember you was through a "session" stored on the server. Instead, this project uses a **JWT** - a signed piece of text the server hands to the browser, saying "this is user #7, verified." The server itself remembers nothing between requests.
- **Why**: a JWT needs no server-side storage (no session table, no session memory), so the backend can be restarted or scaled without losing anyone's login. It also fits a frontend/backend split (Vue talking to Flask over an API) better than classic server sessions.
- **Where**: `routes/auth.py` - `create_access_token(identity=str(user.id))` on login; `verify_jwt_in_request()` checks it on every protected route.

## 2. Why the JWT is stored in localStorage (not a cookie)
- **What it is**: once the browser has the token, it has to keep it somewhere between page loads. The two common spots are `localStorage` (used here) or an `httpOnly` cookie.
- **Why localStorage**: it's the simplest option that matches the rest of the setup - one manual header (`Authorization: Bearer <token>`), no extra CSRF protection, no extra CORS credential config. A cookie is a bit safer against token theft (JavaScript can't read it) but needs that extra setup to not open a different hole (CSRF).
- **Where**: `frontend/src/services/api.js` - `localStorage.setItem('token', ...)` and `headers.Authorization = 'Bearer ' + token`.
- **The honest tradeoff**: localStorage can be read by injected JavaScript if the site ever has an XSS bug; a cookie can't be read that way but is open to CSRF unless protected. This project avoids rendering raw/untrusted HTML, which is what usually causes XSS, so the risk stays low.

## 3. Why Flask for the backend (not Django or Express)
- **What it is**: Flask is a small Python web framework - you add only what you need, piece by piece.
- **Why**: this project is a small API (a few dozen routes), not a huge app with an admin panel, forms, and templating built in (which is what Django gives you, mostly unused here). Flask keeps the code short enough to read end-to-end and explain live.
- **Where**: `backend/app.py` - the whole app is built with `Flask(__name__)` plus a handful of extensions (`flask_cors`, `flask_jwt_extended`, `flask_sqlalchemy`).

## 4. Why Vue 3 with plain JavaScript (not React, not TypeScript)
- **What it is**: Vue is a frontend framework for building the pages; this project uses it with plain `.js`/`.vue` files, no TypeScript.
- **Why**: Vue's single-file components (`<template>` + `<script>` + `<style>` in one `.vue` file) keep each page self-contained and easy to find. Plain JavaScript (no TypeScript) removes a build/type layer that isn't needed for a project this size.
- **Where**: every file in `frontend/src/views/`.

## 5. Why Bootstrap for styling
- **What it is**: a ready-made CSS library with pre-built buttons, tables, forms, alerts, etc.
- **Why**: it gives a clean, consistent look everywhere without hand-writing CSS for every page - useful when the main work is the Flask/Vue/Redis/Celery logic, not visual design.

## 6. Why SQLite as the database
- **What it is**: a database that lives in a single file (`instance/tma.db`), no separate database server to install or run.
- **Why**: it needs zero setup - no server to start, nothing to configure - which matters for a project that must run entirely on one laptop and be demoed without extra installs. A bigger production app would likely use PostgreSQL instead.
- **Where**: `config/settings.py` - `SQLALCHEMY_DATABASE_URI = "sqlite:///.../tma.db"`.

## 7. Why one unified `User` table (not separate tables per role)
- **What it is**: Admin, Trek Staff, and Trekkers are all rows in the *same* `User` table, told apart only by a `role` column (`admin` / `staff` / `user`).
- **Why**: one login system instead of three. Every account checks in/out, gets blocked, and gets found the exact same way, no matter the role - less duplicate code, one place to fix a login bug.
- **Where**: `models/user.py`; `routes/auth.py` - `role_required(role)`.

## 8. Why passwords are hashed, never stored as plain text
- **What it is**: `generate_password_hash(pw)` scrambles the password into something unreadable before saving it; `check_password_hash` checks a login attempt against that scrambled value, never comparing plain text.
- **Why**: if the database were ever leaked, real passwords still wouldn't be exposed. This is a basic security rule, not an optional nice-to-have.
- **Where**: `routes/auth.py` - `register()` and `login()`.

## 9. Why the Redis cache has an expiry (TTL), not forever
- **What it is**: cached trek data is saved with `SETEX` (set + auto-expire), so it disappears on its own after `CACHE_TTL_SECONDS` (default 300s / 5 min).
- **Why**: trek data does change (slots, status). An expiry guarantees stale data can't live forever in the cache, even if we forget to clear it somewhere. It's a safety net on top of the explicit `cache_invalidate(...)` calls.
- **Where**: `services/cache.py` - `cache_set()`.

## 10. Why the cache "fails open" if Redis is down
- **What it is**: every cache function (`cache_get`, `cache_set`, `cache_invalidate`) catches `redis.RedisError` and just does nothing instead of crashing the request.
- **Why**: Redis is a nice-to-have speed boost, not something the app should depend on to function. If Redis is off, the app should still work correctly (just a bit slower, reading straight from the database) instead of the whole site going down.
- **Where**: `services/cache.py`.

## 11. Why Celery (a separate worker process) for background jobs
- **What it is**: CSV export, the daily reminder, and the monthly report run in a completely separate program (`celery worker`), not inside the Flask process that's answering web requests.
- **Why**: these jobs are either slow (building a CSV) or scheduled (daily/monthly) - running them inside a web request would freeze the page until they finish, and Flask has no built-in clock for "run this every day at 8am." Celery solves both: Flask just drops a message in Redis and immediately replies to the browser; the worker does the real work whenever it's free.
- **Where**: `tasks/jobs.py`; triggered from `routes/export.py` via `export_csv.delay(user_id)`.

## 12. Why booking uses one atomic SQL UPDATE, not "read, check, then save"
- **What it is**: instead of reading `available_slots`, checking it in Python, then saving it back (three separate steps), booking runs **one** database statement: `UPDATE treks SET available_slots = available_slots - 1 WHERE status='Open' AND available_slots > 0`.
- **Why**: "read, check, then save" has a race condition - two people could both read "1 slot left" at the same instant, both pass the check, and both book, overselling the trek. A single atomic UPDATE lets the database itself guarantee that only one of two simultaneous requests can succeed (the loser gets `rowcount == 0` and is refused with a 409). This is the actual fix for the "no overbooking" requirement, not just a validation check.
- **Where**: `routes/user.py` - `book(tid)`.

## 13. Why the "app factory" pattern (`create_app()`) instead of one global Flask app
- **What it is**: the whole app is built inside a function, `create_app(config)`, which returns a fresh app each time it's called, instead of one `app = Flask(__name__)` sitting directly in the file.
- **Why**: tests need their own temporary, throwaway database instead of touching the real one. `create_app()` lets `tests/conftest.py` build a test app with a different config (a temp SQLite file) while the normal run still uses the real database - same code, two different setups.
- **Where**: `backend/app.py`; `backend/tests/conftest.py` - `Config.SQLALCHEMY_DATABASE_URI = "sqlite:///...tempfile..."`.

## 14. Why CORS is turned on
- **What it is**: `CORS(app)` in `app.py` tells the browser it's okay for a page running on one address (the Vue dev server, `:5173`) to call an API on a different address (Flask, `:5000`).
- **Why**: without it, the browser blocks the request by default as a security measure (any website could otherwise quietly call APIs on your behalf). Since this project genuinely is two separate dev servers talking to each other, CORS has to be explicitly allowed.
- **Where**: `backend/app.py` - `CORS(app)`.
