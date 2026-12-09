"""Admin API (/api/admin/...).

WHAT: everything the Admin can do - dashboard, treks, staff, trekkers, reports.
WHY : requirement 3.1; only the Admin may call these, so every route has
      @role_required("admin").
HOW : each function reads/validates JSON, changes the DB through the models,
      clears the trek cache when trek data changes, and returns JSON.
"""
from datetime import date

from flask import Blueprint, jsonify, request, send_from_directory
from werkzeug.security import generate_password_hash

from models import db, User, Trek, Booking
from routes.auth import role_required
from services.cache import cache_invalidate
from tasks.jobs import monthly_report, celery, queue, EXPORT_DIR

bp = Blueprint("admin", __name__, url_prefix="/api/admin")

DIFFICULTIES = ("Easy", "Moderate", "Hard")
USER_STATUSES = ("Active", "Inactive", "Blacklisted")
# allowed status changes the Admin can make
ADMIN_TRANSITIONS = {"Pending": ["Approved"], "Approved": ["Open"], "Open": ["Closed"], "Closed": ["Open"]}


def err(msg, code=400):
    """WHAT: build a JSON error reply. WHY: every error has the same shape {error: msg} so Vue can show it. HOW: returns (json, status_code)."""
    return jsonify(error=msg), code


def trek_dict(t):
    """WHAT: convert a Trek row to a plain dict. WHY: Flask can only send JSON, not model objects. HOW: copy the fields; dates become 'YYYY-MM-DD' strings."""
    return {
        "id": t.id, "name": t.name, "location": t.location, "difficulty": t.difficulty,
        "duration": t.duration, "slots": t.slots, "available_slots": t.available_slots,
        "status": t.status, "start_date": t.start_date.isoformat(), "end_date": t.end_date.isoformat(),
        "staff_id": t.staff_id, "staff": t.staff.name if t.staff else None,
    }


def read_trek_form(data, old_start=None):
    """WHAT: validate trek form data from the request.
    WHY : backend validation is authoritative - never trust what the browser sends.
    HOW : convert types (int, date) inside try/except, then check rules (difficulty,
          slots >= 1, start not in the past, end >= start, staff exists).
          old_start = the trek's saved start date when editing, so an old trek can still
          be edited as long as its start date is not changed to another past date.
          Returns (clean_data, None) or (None, error).
    """
    """Validate trek input (backend validation is the authoritative one)."""
    try:
        f = {
            "name": data["name"].strip(), "location": data["location"].strip(),
            "difficulty": data["difficulty"], "duration": int(data["duration"]),
            "slots": int(data["slots"]),
            "start_date": date.fromisoformat(data["start_date"]),
            "end_date": date.fromisoformat(data["end_date"]),
        }
    except (KeyError, ValueError, TypeError, AttributeError):
        return None, "Invalid or missing trek fields."
    if not f["name"] or not f["location"]:
        return None, "Name and location are required."
    if f["difficulty"] not in DIFFICULTIES:
        return None, "Difficulty must be Easy, Moderate or Hard."
    if f["duration"] < 1 or f["slots"] < 1:
        return None, "Duration and slots must be at least 1."
    if f["start_date"] < date.today() and f["start_date"] != old_start:
        return None, "Start date cannot be in the past."
    if f["end_date"] < f["start_date"]:
        return None, "End date must be on/after start date."
    staff_id = data.get("staff_id") or None
    if staff_id:
        staff = db.session.get(User, int(staff_id))
        if not staff or staff.role != "staff":
            return None, "Selected staff does not exist."
    f["staff_id"] = int(staff_id) if staff_id else None
    return f, None


@bp.get("/dashboard")
@role_required("admin")
def dashboard():
    """WHAT: numbers + recent bookings for the Admin dashboard.
    HOW : four COUNT queries and the 5 newest bookings (highest id first).
    """
    recent = Booking.query.order_by(Booking.id.desc()).limit(5).all()
    return jsonify(
        counts={
            "treks": Trek.query.count(),
            "users": User.query.filter_by(role="user").count(),
            "staff": User.query.filter_by(role="staff").count(),
            "bookings": Booking.query.count(),
        },
        recent_bookings=[
            {"id": b.id, "user": b.user.name, "trek": b.trek.name, "date": b.date.isoformat(), "status": b.status}
            for b in recent
        ],
    )


# ---------- treks ----------
@bp.get("/treks")
@role_required("admin")
def list_treks():
    """WHAT: list all treks (newest first) for the Manage Treks page."""
    return jsonify([trek_dict(t) for t in Trek.query.order_by(Trek.id.desc()).all()])


@bp.post("/treks")
@role_required("admin")
def create_trek():
    """WHAT: create a new trek.
    HOW : validate -> available_slots starts equal to slots -> status starts as Pending
          (must be approved before it can open) -> clear trek cache.
    """
    f, e = read_trek_form(request.get_json(silent=True) or {})
    if e:
        return err(e)
    trek = Trek(**f, available_slots=f["slots"], status="Pending")
    db.session.add(trek)
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(trek_dict(trek)), 201


@bp.put("/treks/<int:tid>")
@role_required("admin")
def update_trek(tid):
    """WHAT: edit a trek.
    WHY : the new capacity cannot be below the number already booked.
    HOW : available_slots is recomputed as slots - active bookings so it stays correct.
    """
    trek = db.session.get(Trek, tid)
    if not trek:
        return err("Trek not found", 404)
    f, e = read_trek_form(request.get_json(silent=True) or {}, old_start=trek.start_date)
    if e:
        return err(e)
    booked = Booking.query.filter_by(trek_id=tid, status="Booked").count()
    if f["slots"] < booked:
        return err(f"Slots cannot be less than current bookings ({booked}).")
    for k, v in f.items():
        setattr(trek, k, v)
    trek.available_slots = f["slots"] - booked
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(trek_dict(trek))


@bp.post("/treks/<int:tid>/status")
@role_required("admin")
def trek_status(tid):
    """WHAT: change a trek's status (approve / open / close).
    HOW : ADMIN_TRANSITIONS lists the allowed moves; anything else is refused (400).
    """
    trek = db.session.get(Trek, tid)
    new = (request.get_json(silent=True) or {}).get("status")
    if not trek:
        return err("Trek not found", 404)
    if new not in ADMIN_TRANSITIONS.get(trek.status, []):
        return err(f"Cannot change {trek.status} to {new}.")
    trek.status = new
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(trek_dict(trek))


# ---------- staff ----------
def person_dict(u, count):
    """WHAT: convert a User row to a dict for the staff/trekker tables. HOW: `count` adds an extra number column (treks or bookings)."""
    return {"id": u.id, "name": u.name, "email": u.email, "phone": u.phone, "status": u.status, **count}


@bp.get("/staff")
@role_required("admin")
def list_staff():
    """WHAT: list all Trek Staff with how many treks each manages."""
    return jsonify([
        person_dict(u, {"trek_count": Trek.query.filter_by(staff_id=u.id).count()})
        for u in User.query.filter_by(role="staff").all()
    ])


@bp.post("/staff")
@role_required("admin")
def create_staff():
    """WHAT: Admin creates a Trek Staff account.
    WHY : staff cannot self-register (requirement).
    HOW : validate -> refuse duplicate email -> hash the password -> save with role='staff'.
    """
    d = request.get_json(silent=True) or {}
    name, email, phone, pw = (d.get(k, "").strip() for k in ("name", "email", "phone", "password"))
    if not (name and email and phone) or len(pw) < 6:
        return err("Name, email, contact and a password of 6+ characters are required.")
    if User.query.filter_by(email=email).first():
        return err("Email already registered.", 409)
    staff = User(name=name, email=email, phone=phone, role="staff", status="Active",
                 password_hash=generate_password_hash(pw))
    db.session.add(staff)
    db.session.commit()
    return jsonify(person_dict(staff, {"trek_count": 0})), 201


# ---------- users (trekkers) ----------
@bp.get("/users")
@role_required("admin")
def list_users():
    """WHAT: list all trekkers with their booking counts."""
    return jsonify([
        person_dict(u, {"booking_count": Booking.query.filter_by(user_id=u.id).count()})
        for u in User.query.filter_by(role="user").all()
    ])


def _set_status(uid, role):
    """WHAT: shared helper to activate / deactivate / blacklist a person.
    WHY : staff and trekkers use the same logic, so it is written once.
    HOW : check the person exists AND has the expected role, then set status. role_required
          reads status on every request, so a blacklisted person is blocked immediately.
    """
    u = db.session.get(User, uid)
    new = (request.get_json(silent=True) or {}).get("status")
    if not u or u.role != role:
        return err("Not found", 404)
    if new not in USER_STATUSES:
        return err("Invalid status.")
    u.status = new
    db.session.commit()
    return jsonify(ok=True)


@bp.post("/staff/<int:uid>/status")
@role_required("admin")
def staff_status(uid):
    """WHAT: change a staff member's status (uses _set_status)."""
    return _set_status(uid, "staff")


@bp.post("/users/<int:uid>/status")
@role_required("admin")
def user_status(uid):
    """WHAT: change a trekker's status (uses _set_status)."""
    return _set_status(uid, "user")


@bp.delete("/staff/<int:uid>")
@role_required("admin")
def delete_staff(uid):
    """WHAT: permanently delete a staff account.
    HOW : unassign their treks first (staff_id -> NULL) so no trek points at a
          missing user; Admin can then assign those treks to someone else."""
    u = db.session.get(User, uid)
    if not u or u.role != "staff":
        return err("Not found", 404)
    Trek.query.filter_by(staff_id=uid).update({"staff_id": None})
    db.session.delete(u)
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(ok=True)


@bp.delete("/users/<int:uid>")
@role_required("admin")
def delete_user(uid):
    """WHAT: permanently delete a trekker account.
    WHY : unlike Blacklist, this also removes their booking history.
    HOW : give back the slot held by each active booking, delete their booking
          rows, then the account - all in one commit."""
    u = db.session.get(User, uid)
    if not u or u.role != "user":
        return err("Not found", 404)
    for b in Booking.query.filter_by(user_id=uid, status="Booked").all():
        Trek.query.filter_by(id=b.trek_id).update({"available_slots": Trek.available_slots + 1})
    Booking.query.filter_by(user_id=uid).delete()
    db.session.delete(u)
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(ok=True)


# ---------- reports ----------
@bp.get("/reports")
@role_required("admin")
def reports():
    """WHAT: statistics for the Reports page (historical data).
    HOW : GROUP BY queries - treks per status, bookings per status, and the top 5 treks
          by non-cancelled bookings.
    """
    from sqlalchemy import func
    by_status = dict(db.session.query(Trek.status, func.count(Trek.id)).group_by(Trek.status).all())
    bookings_by_status = dict(db.session.query(Booking.status, func.count(Booking.id)).group_by(Booking.status).all())
    popular = (db.session.query(Trek.name, func.count(Booking.id))
               .join(Booking).filter(Booking.status != "Cancelled")
               .group_by(Trek.id).order_by(func.count(Booking.id).desc()).limit(5).all())
    return jsonify(
        treks_by_status=by_status,
        bookings_by_status=bookings_by_status,
        popular_treks=[{"name": n, "bookings": c} for n, c in popular],
    )


@bp.post("/reports/monthly")
@role_required("admin")
def trigger_monthly_report():
    """WHAT: make + email the monthly report now, instead of waiting for the 1st.
    HOW : queue the same Celery job that beat runs; return its id so the page
          can check when it is done (same pattern as the CSV export).
          503 = Redis is not running, so the job could not be queued."""
    job = queue(monthly_report)
    if not job:
        return jsonify(error="Report service is unavailable right now (is Docker/Redis running?)"), 503
    return jsonify(job_id=job.id), 202


@bp.get("/reports/monthly/<job_id>")
@role_required("admin")
def monthly_report_status(job_id):
    """WHAT: report a monthly-report job's state: pending / done / failed."""
    r = celery.AsyncResult(job_id)
    if r.state == "SUCCESS":
        return jsonify(status="done", url="/api/admin/reports/monthly/file")
    if r.state == "FAILURE":
        return jsonify(status="failed")
    return jsonify(status="pending")


@bp.get("/reports/monthly/file")
@role_required("admin")
def monthly_report_file():
    """WHAT: serve the most recently generated monthly report (HTML, viewed inline)."""
    return send_from_directory(EXPORT_DIR, "monthly_report.html")


@bp.get("/bookings")
@role_required("admin")
def all_bookings():
    """WHAT: every booking in the system, newest first. WHY: requirement - Admin can view all bookings."""
    rows = Booking.query.order_by(Booking.id.desc()).all()
    return jsonify([
        {"id": b.id, "user": b.user.name, "trek": b.trek.name, "date": b.date.isoformat(), "status": b.status}
        for b in rows
    ])
