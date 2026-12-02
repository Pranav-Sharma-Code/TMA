# What you must write yourself (course AI restrictions)

The brief says an AI must not create the data model, the authentication feature, or use Celery.
These conflict with the main requirements (unified user model, auth, Redis/Celery jobs) —
**get an official clarification from the course team before deciding.**

## 1. Models (`backend/models/`)
- One unified User table with a role (admin / staff / user) and status (Active / Inactive / Blacklisted).
- Trek: name, location, difficulty, duration, slots, status (Pending/Approved/Open/Closed/Completed), start/end date, staff (FK to User).
- Booking: user FK, trek FK, date, status (Booked/Cancelled/Completed).
- Constraints: prevent duplicate *active* booking per (user, trek); slots >= 0.
- Create tables with `db.create_all()` at startup; seed exactly one Admin programmatically.

## 2. Authentication (`backend/routes/auth.py`)
- `POST /api/auth/register` (trekkers only), `POST /api/auth/login` -> `{token, role, name}`.
- Reject Inactive/Blacklisted accounts at login AND on every protected request.
- A `role_required("admin")` style decorator used on every protected route.

## 3. Celery (`backend/tasks/`)
- Daily reminder, monthly admin report (1st of month), user CSV export (`POST /api/user/export`, `GET /api/user/export/<job>` -> `{status: pending|done|failed, url}`).
- Redis is the broker.

## 4. Route logic that depends on the above
The frontend already calls these (all JSON, Bearer token). Implement them in `backend/routes/`:

| Method | Path | Notes |
|---|---|---|
| GET | /api/admin/dashboard | `{counts:{treks,users,staff,bookings}, recent_bookings:[{id,user,trek,date,status}]}` |
| GET/POST | /api/admin/treks | list rows: id,name,location,difficulty,duration,slots,available_slots,status,staff,staff_id,start_date,end_date |
| PUT | /api/admin/treks/<id> | update |
| POST | /api/admin/treks/<id>/status | `{status}` validate transitions |
| GET/POST | /api/admin/staff | rows: id,name,email,phone,status,trek_count |
| POST | /api/admin/staff/<id>/status | Active/Inactive/Blacklisted |
| GET | /api/admin/users | rows: id,name,email,phone,status,booking_count |
| POST | /api/admin/users/<id>/status | same |
| GET | /api/staff/treks | only treks assigned to caller; add `participants` count |
| GET | /api/staff/treks/<id> | 403 if not assigned; includes `participants:[{id,name,phone,status}]` |
| POST | /api/staff/treks/<id>/slots, /status | assigned staff only |
| GET | /api/user/treks | Approved/Open treks + `booked` flag; use `cached()` from services/cache.py |
| POST | /api/user/treks/<id>/book | in ONE transaction: check Open, not duplicate, slots > 0 (verify in DB, not cache), decrement |
| GET | /api/user/bookings | rows: id,trek,location,start_date,end_date,date,status |
| POST | /api/user/bookings/<id>/cancel | restore slot |

Call `cache_invalidate(...)` (services/cache.py) whenever trek data or availability changes.

## 5. Also needed
- Tests for overbooking, duplicate booking, role checks (pytest).
- ER diagram + 5-page report, video, README run commands, then ZIP with a single root folder.
