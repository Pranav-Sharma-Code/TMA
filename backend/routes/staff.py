"""Trek Staff API (/api/staff/...).

WHAT: staff see and manage ONLY the treks the Admin assigned to them, and can
      edit their own profile.
WHY : requirement 3.2 + business rule "only the assigned staff may manage a trek".
HOW : every route uses @role_required("staff"), and every route that takes a
      trek id goes through my_trek_or_none() (ownership check) -> 403 otherwise.
"""
from flask import Blueprint, jsonify, request

from models import db, Trek, Booking
from routes.auth import role_required, current_user
from services.cache import cache_invalidate
from services.profile import profile_dict, save_profile

bp = Blueprint("staff", __name__, url_prefix="/api/staff")

# allowed status changes for staff
STAFF_TRANSITIONS = {
    "Approved": ["Open"],
    "Open": ["Closed", "Completed"],
    "Closed": ["Open", "Completed"],
}


def err(msg, code=400):
    """WHAT: build a JSON error reply {error: msg} with a status code."""
    return jsonify(error=msg), code


def my_trek_or_none(tid):
    """WHAT: load a trek only if it belongs to the calling staff member.
    WHY : without this, staff could manage someone else's trek by changing the id in the URL.
    HOW : compare trek.staff_id with the logged-in user's id; return None if it does not match.
    """
    trek = db.session.get(Trek, tid)
    if trek and trek.staff_id == current_user().id:
        return trek
    return None


def trek_dict(t):
    """WHAT: convert a Trek row to a JSON-friendly dict (dates as strings)."""
    return {
        "id": t.id, "name": t.name, "location": t.location, "difficulty": t.difficulty,
        "duration": t.duration, "slots": t.slots, "available_slots": t.available_slots,
        "status": t.status, "start_date": t.start_date.isoformat(), "end_date": t.end_date.isoformat(),
    }


@bp.get("/treks")
@role_required("staff")
def my_treks():
    """WHAT: the staff dashboard - my assigned treks plus participant counts."""
    treks = Trek.query.filter_by(staff_id=current_user().id).all()
    return jsonify([
        {**trek_dict(t), "participants": Booking.query.filter_by(trek_id=t.id, status="Booked").count()}
        for t in treks
    ])


@bp.get("/treks/<int:tid>")
@role_required("staff")
def trek_detail(tid):
    """WHAT: one assigned trek with its participant list.
    HOW : ownership check first (403), then list all bookings of that trek.
    """
    trek = my_trek_or_none(tid)
    if not trek:
        return err("This trek is not assigned to you.", 403)
    bookings = Booking.query.filter_by(trek_id=tid).all()
    return jsonify({
        **trek_dict(trek),
        "participants": [{"id": b.id, "name": b.user.name, "phone": b.user.phone, "status": b.status} for b in bookings],
    })


@bp.post("/treks/<int:tid>/slots")
@role_required("staff")
def update_slots(tid):
    """WHAT: change a trek's total capacity.
    WHY : capacity cannot drop below people already booked.
    HOW : available_slots = new total - active bookings; then clear the cache.
    """
    trek = my_trek_or_none(tid)
    if not trek:
        return err("This trek is not assigned to you.", 403)
    try:
        new_total = int((request.get_json(silent=True) or {}).get("slots"))
    except (TypeError, ValueError):
        return err("Slots must be a number.")
    booked = Booking.query.filter_by(trek_id=tid, status="Booked").count()
    if new_total < booked:
        return err(f"Slots cannot be less than current bookings ({booked}).")
    trek.slots = new_total
    trek.available_slots = new_total - booked
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(trek_dict(trek))


@bp.post("/treks/<int:tid>/status")
@role_required("staff")
def update_status(tid):
    """WHAT: open / close / complete an assigned trek.
    HOW : STAFF_TRANSITIONS lists allowed moves. On Completed, every Booked booking
          becomes Completed so it shows in the trekkers' history.
    """
    trek = my_trek_or_none(tid)
    if not trek:
        return err("This trek is not assigned to you.", 403)
    new = (request.get_json(silent=True) or {}).get("status")
    if new not in STAFF_TRANSITIONS.get(trek.status, []):
        return err(f"Cannot change {trek.status} to {new}.")
    trek.status = new
    if new == "Completed":  # keep history: booked -> completed
        Booking.query.filter_by(trek_id=tid, status="Booked").update({"status": "Completed"})
    db.session.commit()
    cache_invalidate("treks:open")
    return jsonify(trek_dict(trek))


# ---------- profile (shared rules live in services/profile.py) ----------
@bp.get("/profile")
@role_required("staff")
def get_profile():
    """WHAT: return my profile details for the Profile page."""
    return jsonify(profile_dict(current_user()))


@bp.put("/profile")
@role_required("staff")
def update_profile():
    """WHAT: update my name and contact number (email is the login id, so it stays)."""
    error = save_profile(current_user(), request.get_json(silent=True) or {})
    if error:
        return err(error)
    return jsonify(profile_dict(current_user()))
