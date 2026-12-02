# What my routes expect from YOUR code

The routes in `backend/routes/{admin,staff,user}.py` import these names. Write them, then register the blueprints.

## `backend/models/__init__.py` must export `db, User, Trek, Booking`
(`db = SQLAlchemy()`; keep it simple — three tables.)

| Model | Columns used by the routes |
|---|---|
| User | id, name, email (unique), phone, password_hash, role (`admin`/`staff`/`user`), status (`Active`/`Inactive`/`Blacklisted`) |
| Trek | id, name, location, difficulty, duration (int), slots (int), available_slots (int), status (`Pending/Approved/Open/Closed/Completed`), start_date (Date), end_date (Date), staff_id (FK User.id), relationship `staff` |
| Booking | id, user_id (FK), trek_id (FK), date (Date), status (`Booked/Cancelled/Completed`), relationships `user`, `trek` |

Also: `db.create_all()` at startup and seed exactly one Admin.

## `backend/routes/auth.py` must export
- `role_required("admin" | "staff" | "user")` – decorator: 401 if not logged in, 403 if wrong role, and blocks Inactive/Blacklisted accounts.
- `current_user()` – returns the logged-in `User`.
- Blueprint with `POST /api/auth/register`, `POST /api/auth/login` -> `{token, role, name}`.

## `backend/app.py`
Inside `create_app`, after db/JWT init, register: `routes.admin.bp`, `routes.staff.bp`, `routes.user.bp`, your auth blueprint.

## Celery (yours): CSV export
- `POST /api/user/export` -> `{job_id}`; `GET /api/user/export/<job_id>` -> `{status: pending|done|failed, url}`.
- CSV columns: User ID, Trek Name, Location, Booking Status, Dates.
- Daily reminder + monthly admin report also yours.

## Viva cheat-sheet for what I wrote
- **Overbooking**: one `UPDATE ... WHERE status='Open' AND available_slots>0`; rowcount 0 = refuse. DB does it atomically.
- **Duplicates**: check for existing `Booked` row (also add a DB constraint in your model).
- **Staff ownership**: `my_trek_or_none()` on every staff trek route.
- **Caching**: `cached("treks:open", ...)`, TTL from config, `cache_invalidate` after every change; booking never reads the cache.
- **Status rules**: transition dicts `ADMIN_TRANSITIONS` / `STAFF_TRANSITIONS`.
