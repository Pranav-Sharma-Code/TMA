"""Profile helpers shared by trekkers (routes/user.py) and staff (routes/staff.py).

WHAT: read and update the logged-in person's own name and contact number.
WHY : both roles have the same profile page, so the rules are written once.
HOW : email is the login id, so it is shown but never changed here.
"""
from models import db


def profile_dict(user):
    """WHAT: the fields shown on the Profile page."""
    return {"name": user.name, "email": user.email, "phone": user.phone}


def save_profile(user, data):
    """WHAT: validate and save a new name + contact number.
    HOW : returns an error message if the input is invalid, otherwise None."""
    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    if not name or not (phone.isdigit() and len(phone) == 10):
        return "Name is required and contact must be 10 digits."
    user.name, user.phone = name, phone
    db.session.commit()
    return None
