# Roadmap - how to build TMA step by step

Rule of the brief: write the data model, authentication and Celery parts YOURSELF (or get written clarification from the course team). Use this file as a plan, not as code to copy.
Each phase says: **Learn first -> Build -> How -> Check it works**. Resources are in `backend/README.md` and `frontend/README.md`.
Commit to GitHub after every phase (the course checks your history).

---

## Phase 0 - Setup (half a day)
**Learn first:** Python venv + pip, Node/npm basics, Git basics (`add`, `commit`, `push`).
**Build:** project folder with `frontend/`, `backend/`, `instance/`, `requirements.txt`, `README.md`, `.env.example`, `.gitignore`.
**How:**
1. `python -m venv .venv`, activate it, `pip install Flask Flask-SQLAlchemy Flask-CORS Flask-JWT-Extended python-dotenv redis celery pytest`.
2. `npm create vite@latest frontend` (Vue, JavaScript), then `npm install bootstrap vue-router`.
3. Put secrets in `.env`, list only names in `.env.example`.
4. Redis server (not a pip package): install Docker Desktop and run `docker run -d --name tma-redis --restart unless-stopped -p 6379:6379 redis:7-alpine`, or install Memurai. Check: `PONG` from `docker exec tma-redis redis-cli ping`.
**Check:** `python app.py` prints a Flask server; `npm run dev` shows the Vue page.

## Phase 1 - Data model (1-2 days)  *(restricted: write it yourself)*
**Learn first:** SQL tables, primary/foreign keys, one-to-many; SQLAlchemy models and relationships; ER diagrams.
**Build:** tables `User` (role: admin/staff/user, status: Active/Inactive/Blacklisted), `Trek`, `Booking`.
**How:**
1. Draw the ER diagram on paper first (the report needs it).
2. Create the shared `db = SQLAlchemy()` in `models/__init__.py` ABOVE the model imports (each model does `from . import db`; wrong order = circular import).
   One class per table in `backend/models/`; add constraints (slots never below 0, one active booking per user+trek).
3. A function that creates the tables and seeds exactly ONE Admin when the app starts.
**Check:** start the app twice - tables are created once, there is still only one Admin.

## Phase 2 - Authentication and roles (1-2 days)  *(restricted: write it yourself)*
**Learn first:** password hashing (not encryption), what a JWT is, HTTP status codes 401 vs 403, Python decorators.
**Build:** `POST /api/auth/register` (trekker only), `POST /api/auth/login`, a `role_required` decorator.
**How:**
1. Register: validate input -> reject duplicate email -> store the hash, never the password.
2. Login: compare hash -> refuse non-Active accounts -> return a token + role.
3. Decorator: no token = 401; user not Active or wrong role = 403; re-read the user from the DB on every request so blacklisting works at once.
4. Set how long a login lasts (`JWT_ACCESS_TOKEN_EXPIRES`, e.g. 8 hours; the default is only 15 minutes).
**Check:** call each protected route with no token, wrong role and a blacklisted user.

## Phase 3 - Admin features (2-3 days)
**Learn first:** Flask Blueprints, JSON requests/responses, input validation, search with SQL `LIKE`.
**Build:** dashboard counts + recent bookings; create/edit treks; approve/open/close with allowed status transitions; create staff; assign staff to treks; list/search users and staff; blacklist/deactivate; reports.
**How:**
1. One blueprint file `routes/admin.py`, every route behind `@role_required("admin")`.
2. Keep allowed status changes in one dictionary (Pending -> Approved -> Open <-> Closed -> Completed) and check it.
3. Return clear JSON errors with correct status codes.
4. Validate the trek form: end date not before start date; a NEW trek cannot start in the past (an old trek stays editable).
**Check:** write pytest tests for each route and for "staff/user get 403".

## Phase 4 - Staff features (1 day)
**Learn first:** ownership checks (a staff member may touch only their own treks).
**Build:** my treks, trek detail with participants, change slots, Open/Closed, mark completed.
**How:** a helper that loads a trek only if `trek.staff_id == current user`; otherwise 404/403. Completing a trek turns Booked bookings into Completed.
**Check:** staff A cannot read or change staff B's trek.

## Phase 5 - Trekker features and safe booking (2 days)
**Learn first:** database transactions, race conditions, why `check then update` is unsafe, atomic `UPDATE ... WHERE available_slots > 0`.
**Build:** browse/search/filter, book, cancel (give the slot back), my bookings/history, edit profile.
**How:**
1. Book = ONE atomic `UPDATE trek SET available_slots = available_slots - 1 WHERE id=? AND status='Open' AND available_slots > 0`; zero rows changed = refuse.
2. Also a database rule against duplicate active bookings and slots below 0.
3. Cancel = mark Cancelled and add 1 slot back.
**Check:** test booking a 1-slot trek twice, booking twice as the same user, booking a Closed trek.

## Phase 6 - Redis cache (half a day)
**Learn first:** key/value stores, TTL, cache-aside, invalidation.
**Build:** cache the open-treks list with an expiry; clear it when a trek or its slots change.
**How:** read cache -> miss -> query DB -> store with TTL; if Redis is down, fall back to the DB. Booking never reads the cache.
**Check:** change a trek and confirm the list updates; stop Redis and confirm the app still works.

## Phase 7 - Background jobs (2 days)  *(Celery is restricted: write it yourself)*
**Learn first:** what a queue and worker are, `.delay()`, Celery beat and crontab, running a worker on Windows (`-P solo`).
**Build:** (a) CSV export triggered by the trekker, (b) daily reminder, (c) monthly Admin report.
**How:**
1. Celery app with Redis as broker and result backend.
2. Start the worker with `python -m celery -A tasks.jobs.celery worker -P solo --loglevel=info` (run it from `backend/`).
3. Export: POST starts the job and returns a job id; Vue polls a status URL every 2 s; when done, download with the token (a plain link cannot send the token).
4. Reminders/report: tasks in the beat schedule; the brief wants email/SMS/Google Chat for reminders and the report emailed to the Admin.
**Check:** with Redis + worker + beat running, click Export and get the file.
Stuck on "Export started"? The worker is not running.

## Phase 8 - Frontend (4-5 days, can start after Phase 2)
**Learn first:** ES6, Bootstrap grid and components, Vue 3 Composition API (`<script setup>`, `ref`, `computed`), Vue Router, `fetch` with `Authorization: Bearer`.
**Build:** the 12 wireframe screens: Login, Register, Admin x4, Staff x2, Trekker x3.
**How:**
1. `services/api.js`: one fetch wrapper that adds the token and throws readable errors; on 401 while logged in, clear the token and go to the login page.
2. Router with role guards (user experience only - the backend is the real security).
3. One view per screen; small shared pieces for loading/error/empty states and status badges.
4. Validate in the browser AND in the backend.
**Check:** log in as each role and click through every screen.

## Phase 9 - Tests, docs, report (2 days)
**Learn first:** pytest fixtures, Flask test client.
**Build:** tests for roles, booking rules and status transitions; final README (setup, run, demo accounts); ER diagram; report (max 5 pages incl. honest AI declaration); 5-10 minute video.
**Check:** the manual end-to-end flow: Admin creates trek + staff -> assigns -> staff opens -> trekker books -> history/report/export.

## Phase 10 - Package and viva prep (1 day)
1. Set `PROJECT_NAME` at the top of `make_zip.py` to the name the course asks for, then run `python make_zip.py`. It leaves out itself, `.env`, the database, `.venv`, `node_modules`, `dist`, `learning_reference/`, the brief and the Docker guide. Open the ZIP and confirm ONE root folder and at least one `.py` file.
2. Validate with the course Google Form, submit, download it from the portal and check it.
3. Practice: start everything from scratch in under 10 minutes; add a field, an endpoint and a filter live; explain each function aloud.

---

## Daily run order
1. Open Docker Desktop (Redis) -> 2. `.venv\Scripts\python backend\app.py` -> 3. Celery worker (from `backend/`) -> 4. `npm run dev` (from `frontend/`) -> http://localhost:5173

---

## Learn-before-build order (short version)
1. Python + ES6 JavaScript
2. HTML/CSS + Bootstrap
3. SQL + SQLAlchemy -> **Phase 1**
4. Flask + JWT + decorators -> **Phase 2, 3, 4**
5. Transactions/concurrency -> **Phase 5**
6. Vue 3 (Composition API) + Router + fetch -> **Phase 8**
7. Redis -> **Phase 6**
8. Celery -> **Phase 7**
9. pytest -> **Phase 9**

Suggested pace: about 3-4 weeks full-time, or 6-8 weeks part-time (2-3 hours a day). Do not skip the learning step for a phase - the viva tests understanding, not just a working app.
