# TMA V2 - Trekking Management Application
Flask + Vue 3 + Bootstrap + SQLite + Redis/Celery.

## Setup (once)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd frontend && npm install
copy .env.example .env
```
If SQLAlchemy fails with "Application Control policy blocked": `pip install --no-binary sqlalchemy --force-reinstall --no-deps sqlalchemy`

### Email (optional)
Daily reminders and the monthly admin report are sent by email. Fill in `SMTP_*` in `.env`
(see the comments in `.env.example` for a Gmail App Password) to actually send them; left
blank, the jobs still run and just print/save the report instead of emailing it. The monthly
report goes to the email on the Admin account. Emails are sent by the Celery worker, so Redis
and the worker must both be running.

## Run (separate terminals, Redis running)
```
python backend/app.py                                              # API  :5000
cd frontend && npm run dev                                         # UI   :5173
cd backend && python -m celery -A tasks.jobs.celery worker -P solo --loglevel=info
cd backend && python -m celery -A tasks.jobs.celery beat --loglevel=info
```
DB tables and the single Admin are created automatically at start-up.

## Tests
`cd backend && python -m pytest tests`

## Demo accounts
Admin: see `init_db` (change before submitting). Staff are created by Admin; trekkers self-register.

## Rules from the project brief

### DO
- Stack: Flask API, Vue (plain JavaScript), Bootstrap, SQLite, Redis (with expiry), Celery for batch jobs.
- Run fully on the local machine; install everything before the viva (no installs during the viva).
- Create the SQLite DB programmatically (model/table code) and seed exactly one Admin programmatically.
- Three roles: Admin (pre-seeded, no registration), Trek Staff (created by Admin), Trekker (self-registers).
- Admin: dashboard (treks/users/staff/bookings + recent bookings), manage treks, create/manage staff, assign staff to treks, search users/staff/treks, blacklist/deactivate, reports and history.
- Staff: see only assigned treks, manage slots and Open/Closed status, view participants, mark started/completed.
- Trekker: register, login, edit profile, browse/search/filter (difficulty, location, duration), book, cancel, view bookings and history.
- Business rules: no overbooking; only Open treks bookable; no duplicate active booking; only the assigned staff manages a trek; keep cancelled/completed history; blacklisted accounts cannot log in.
- Validate input on frontend AND backend (backend is authoritative); check roles on every protected backend route; return clear status codes and JSON errors.
- Use a transaction/constraint for booking so simultaneous requests cannot oversell slots.
- Redis cache for frequently read trek data with a TTL; invalidate when trek data or slots change; check availability in the DB when booking (never trust the cache).
- Jobs: daily reminder (email/SMS/Google Chat), monthly Admin report on the 1st (HTML/PDF, emailed), user-triggered CSV export (async, alert when ready; columns: User ID, Trek Name, Location, Booking Status, Dates).
- Keep secrets out of source control; provide `.env.example`.
- Document exact setup/run commands (backend, frontend, Redis, worker, beat) and demo accounts.
- Test the full flow: Admin creates trek/staff -> assigns -> staff manages -> trekker books -> history/report/export.
- Keep the code simple enough to explain and modify live in the viva.
- Report (max 5 pages): student details, problem + approach, honest AI/LLM declaration, libraries, ER diagram, API endpoints, video drive link.
- Video: 5-10 min (intro 30s, approach 30s, key features 90s, extras 30s); drive link set to "anyone with the link".
- Submit one ZIP with a single project folder at its root, containing frontend/, backend/, requirements.txt, README.md, .env.example and at least one .py file; validate with the Google Form first, then download and check the uploaded ZIP.
- Keep a genuine GitHub history (Git Tracker milestones) and cite any borrowed idea.

### DO NOT
- Do not use any other database, CSS framework or hosted-only dependency (no Tailwind, MySQL, etc.).
- Do not build the UI with Jinja templates (Jinja only as a Vue CDN entry point).
- Do not create the database manually (e.g. DB Browser).
- Do not allow public registration for Admin or Staff.
- Do not rely on hidden Vue buttons as access control.
- Do not let stale cache authorize a booking.
- Do not commit secrets, the local DB or unnecessary generated files (node_modules, dist, .venv) to the ZIP.
- Do not put other files or folders beside the project folder at the ZIP root.
- Do not use AI to create the data model, the authentication feature, or Celery (brief restriction) - write these yourself; confirm the interpretation with the course team.
- Do not submit AI-generated code you cannot explain or modify.
- Do not share the code or upload it to a public repository until the final grade.
- Do not copy code from other students or external sources.
- Do not install anything during the viva; app must start within 10 minutes after checksum verification.
- Do not be rude or non-cooperative in the viva.
