# How the Code is Organized (Easy Guide)

Two folders, two languages, one API in between:

```
frontend (Vue, JavaScript)  <-- JSON over HTTP -->  backend (Flask, Python)
```

The frontend never touches the database directly. It only calls URLs like
`/api/user/treks` and gets JSON back. All the real rules (who can book, who
can see what) live in the backend.

## backend/ - folder by folder

| Folder/File | What it holds |
|---|---|
| `app.py` | Starts everything. Builds the Flask app, connects the database, turns on JWT login, and registers every route file. This is the file to open first. |
| `config/settings.py` | One place for settings (database file location, Redis URL, secret key, cache TTL). |
| `models/` | The 3 database tables, one file each: `user.py`, `trek.py`, `booking.py`. `models/__init__.py` collects them so other files can just write `from models import db, User, Trek, Booking`. `setup.py` creates the tables and the one Admin account on startup. |
| `routes/` | The actual API endpoints, grouped by who uses them: `auth.py` (login/register, shared by everyone), `admin.py`, `staff.py`, `user.py` (trekker actions like browse/book/cancel), `export.py` (CSV download). |
| `services/cache.py` | Small helper functions to read/write Redis. Used to speed up the trek list. |
| `tasks/jobs.py` | Background jobs that run outside a normal web request: CSV export, daily reminder, monthly report. Powered by Celery. |
| `tests/` | Pytest files that check the important rules (see `test_booking.py`, `test_roles.py`, `test_treks.py`). |

## frontend/src/ - folder by folder

| Folder/File | What it holds |
|---|---|
| `main.js` | Starts the Vue app. |
| `router/index.js` | Which URL shows which page (e.g. `/login` -> `Login.vue`). |
| `services/api.js` | The ONLY place that talks to the backend. Remembers the login token, attaches it to every request, and handles errors in one place so pages don't repeat that code. |
| `views/` | One file per page (`Login.vue`, `BrowseTreks.vue`, `AdminDashboard.vue`, ...). |
| `components/` | Small reusable pieces used by several pages (a loading/error wrapper, a status badge). |

## Trace one real request, start to finish

This is the fastest way to actually understand the code: follow ONE click
through every file it touches. Example - a trekker clicks "Book":

1. **`BrowseTreks.vue`** - button click calls `api('/user/treks/5/book', { method: 'POST' })`.
2. **`frontend/src/services/api.js`** - adds the header `Authorization: Bearer <token>` (token was saved in localStorage at login) and sends the request to `/api/user/treks/5/book`.
3. **`backend/routes/user.py` -> `book(tid)`** - this function runs:
   - `@role_required("user")` (in `routes/auth.py`) checks the token is valid, the account is Active, and the role is `"user"`. If not, it stops here with 401/403.
   - Checks the trekker doesn't already have an active booking for this trek (409 if they do).
   - Runs **one** atomic database update: "take a slot only if the trek is Open AND has slots left." If two people click at the same exact time for the last slot, the database guarantees only one of these updates succeeds - that's how overbooking is prevented.
   - Saves the new `Booking` row and commits.
   - Clears the Redis cache key `treks:open` so the next browse shows the updated slot count.
4. **Response goes back** as JSON (`{ok: true}`, status 201).
5. **`api.js`** sees a 2xx status and returns the data to `BrowseTreks.vue`, which updates the screen.

Once this one flow makes sense, every other route (cancel, admin create trek,
staff close a trek...) follows the same shape: Vue view -> `api.js` ->
a `routes/*.py` function -> `models` -> database -> JSON response.

## Tips for reading code you didn't write

- Start at `backend/app.py`, not in the middle of a random file.
- Every function already has a `WHAT` / `WHY` / `HOW` comment above it - read that before reading the code itself.
- Don't try to read a whole file top to bottom. Pick one user action (e.g. "cancel a booking") and follow it through the files, like the example above.
- If something is confusing, search for its name across both folders (e.g. search `cache_invalidate` to see every place that clears the cache).
