"""Trekker API (/api/user/...).

WHAT: browse treks, book, cancel, booking history and profile.
WHY : requirement 3.3; only trekkers may call these (@role_required("user")).
HOW : the trek list is cached in Redis; booking itself always checks the DB.
      CSV export lives in routes/export.py.
"""
from datetime import date

from flask import Blueprint, jsonify, request

from models import db, Trek, Booking
from routes.auth import role_required, current_user
from services.cache import cached, cache_invalidate

bp = Blueprint("user", __name__, url_prefix="/api/user")


def err(msg, code=400):
    """WHAT: build a JSON error reply {error: msg} with a status code."""
    return jsonify(error=msg), code


def trek_dict(t):
    """WHAT: convert a Trek row to a JSON-friendly dict (dates as strings)."""
    return {
        "id": t.id, "name": t.name, "location": t.location, "difficulty": t.difficulty,
        "duration": t.duration, "available_slots": t.available_slots, "status": t.status,
        "start_date": t.start_date.isoformat(), "end_date": t.end_date.isoformat(),
    }


@bp.get("/treks")
@role_required("user")
def browse():
    """WHAT: list Approved/Open treks for the Browse page.
    WHY : this is the most-read data, so it is cached (requirement: Redis caching).
    HOW : cached() returns the shared list from Redis or the DB; then we add a per-user
          `booked` flag (not cached, because it differs for each user).
    """
    # The trek list is cached in Redis (expires after CACHE_TTL_SECONDS).
    # The per-user "booked" flag is added after, so the cache stays shared.
    treks = cached("treks:open", lambda: [
        trek_dict(t) for t in Trek.query.filter(Trek.status.in_(["Approved", "Open"])).all()
    ])
    mine = {b.trek_id for b in Booking.query.filter_by(user_id=current_user().id, status="Booked")}
    return jsonify([{**t, "booked": t["id"] in mine} for t in treks])


@bp.post("/treks/<int:tid>/book")
@role_required("user")
def book(tid):
    """WHAT: book a trek - the most important business rule.
    WHY : must never oversell, never double-book, and only Open treks are bookable.
    HOW : 1. refuse if this user already has an active booking (409)
          2. ONE atomic UPDATE: available_slots - 1 WHERE status='Open' AND available_slots > 0.
             The database runs it as a single step, so if two people race for the last
             slot only one UPDATE matches a row; the other gets rowcount 0 -> refused.
          3. insert the Booking and commit (both together = one transaction)
          4. clear the cache so everyone sees the new slot count.
    """
    user = current_user()
    trek = db.session.get(Trek, tid)
    if not trek:
        return err("Trek not found", 404)
    if Booking.query.filter_by(user_id=user.id, trek_id=tid, status="Booked").first():
        return err("You already have an active booking for this trek.", 409)

    # Atomic "take one slot": the UPDATE only succeeds if the trek is still Open
    # AND has a free slot, checked against the DATABASE (never the cache).
    # Two simultaneous requests for the last slot -> only one UPDATE matches.
    taken = Trek.query.filter(
        Trek.id == tid, Trek.status == "Open", Trek.available_slots > 0
    ).update({"available_slots": Trek.available_slots - 1}, synchronize_session=False)
    if taken == 0:
        db.session.rollback()
        return err("This trek is not open or has no free slots.", 409)

    db.session.add(Booking(user_id=user.id, trek_id=tid, date=date.today(), status="Booked"))
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(ok=True), 201


@bp.get("/bookings")
@role_required("user")
def my_bookings():
    """WHAT: all of my bookings (any status) - used for dashboard and history pages."""
    rows = Booking.query.filter_by(user_id=current_user().id).order_by(Booking.id.desc()).all()
    return jsonify([
        {"id": b.id, "trek": b.trek.name, "location": b.trek.location,
         "start_date": b.trek.start_date.isoformat(), "end_date": b.trek.end_date.isoformat(),
         "date": b.date.isoformat(), "status": b.status}
        for b in rows
    ])


@bp.post("/bookings/<int:bid>/cancel")
@role_required("user")
def cancel(bid):
    """WHAT: cancel my booking.
    HOW : only my own (else 404), only if still Booked and the trek is not completed;
          the slot is given back with an atomic +1 UPDATE.
    """
    b = db.session.get(Booking, bid)
    if not b or b.user_id != current_user().id:
        return err("Booking not found", 404)
    if b.status != "Booked":
        return err("Only active bookings can be cancelled.")
    if b.trek.status == "Completed":
        return err("This trek is already completed.")
    b.status = "Cancelled"
    Trek.query.filter_by(id=b.trek_id).update({"available_slots": Trek.available_slots + 1})
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(ok=True)


# ---------- profile ----------
@bp.get("/profile")
@role_required("user")
def get_profile():
    """WHAT: return my profile details for the Profile page."""
    u = current_user()
    return jsonify(name=u.name, email=u.email, phone=u.phone)


@bp.put("/profile")
@role_required("user")
def update_profile():
    """WHAT: update my name and contact number.
    WHY : email is the login id, so it is not editable here.
    HOW : validate on the backend (name required, phone 10 digits), then save.
    """
    d = request.get_json(silent=True) or {}
    name, phone = str(d.get("name", "")).strip(), str(d.get("phone", "")).strip()
    if not name or not (phone.isdigit() and len(phone) == 10):
        return err("Name is required and contact must be 10 digits.")
    u = current_user()
    u.name, u.phone = name, phone
    db.session.commit()
    return jsonify(name=u.name, email=u.email, phone=u.phone)
