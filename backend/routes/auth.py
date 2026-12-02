"""Login, registration and the access-control decorator.

Flow: register -> password hashed -> login checks hash -> server gives a signed token (JWT)
-> browser sends it as `Authorization: Bearer <token>` -> role_required decodes it,
loads the user from the DB and checks role + status on EVERY request.
"""
from functools import wraps

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, verify_jwt_in_request, get_jwt_identity
from werkzeug.security import check_password_hash, generate_password_hash

from models import db, User

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def current_user():
    """WHAT: return the User who sent this request.
    WHY : routes need to know who is calling (e.g. "my bookings", "my treks").
    HOW : the token stores the user id; read it and load that row from the DB."""
    return db.session.get(User, int(get_jwt_identity()))


def role_required(role):
    """WHAT: decorator that protects a route - e.g. @role_required("admin").

    WHY : hiding a button in Vue is not security; anyone can call the API directly.
          The backend must check every request itself.
    HOW : 1. no/invalid token        -> 401 (not logged in)
          2. user missing or not Active (Inactive/Blacklisted) -> 403
             (checked from the DB each time, so blacklisting works instantly,
              even if the user still holds an old token)
          3. wrong role              -> 403
          4. otherwise run the real route function.
    """
    def decorator(fn):
        @wraps(fn)   # keeps the original function name (Flask needs unique names)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
            except Exception:
                return jsonify(error="Please log in."), 401
            user = current_user()
            if not user or user.status != "Active":
                return jsonify(error="Account is not active."), 403   # blacklisted users blocked even with old token
            if user.role != role:
                return jsonify(error="You are not allowed to do this."), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@bp.post("/register")
def register():
    """WHAT: trekker self-registration (POST /api/auth/register).
    WHY : only trekkers may sign up themselves; staff are created by admin and
          the admin is seeded.
    HOW : validate fields -> refuse duplicate email (409) -> hash password ->
          save with role forced to "user"."""
    d = request.get_json(silent=True) or {}
    name, email, phone, pw = (str(d.get(k, "")).strip() for k in ("name", "email", "phone", "password"))
    if not name or "@" not in email or len(pw) < 6 or not phone.isdigit() or len(phone) != 10:
        return jsonify(error="Please fill all fields correctly."), 400
    if User.query.filter_by(email=email).first():
        return jsonify(error="Email already registered."), 409
    db.session.add(User(name=name, email=email, phone=phone, role="user", status="Active",
                        password_hash=generate_password_hash(pw)))   # role is forced to "user": nobody can self-register as admin
    db.session.commit()
    return jsonify(ok=True), 201


@bp.post("/login")
def login():
    """WHAT: login for all three roles (POST /api/auth/login).
    WHY : one login page; the returned role tells Vue which dashboard to open.
    HOW : find user by email -> compare password with the stored hash ->
          block non-Active accounts -> create a signed JWT containing the user id
          -> return {token, role, name}."""
    d = request.get_json(silent=True) or {}
    user = User.query.filter_by(email=str(d.get("email", "")).strip()).first()
    if not user or not check_password_hash(user.password_hash, str(d.get("password", ""))):
        return jsonify(error="Wrong email or password."), 401        # same message for both -> don't leak which is wrong
    if user.status != "Active":
        return jsonify(error=f"Account is {user.status.lower()}."), 403
    token = create_access_token(identity=str(user.id))
    return jsonify(token=token, role=user.role, name=user.name)
