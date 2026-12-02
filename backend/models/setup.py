from werkzeug.security import generate_password_hash

from .db import db
from .user import User


def init_db(app):
    """WHAT: create all tables and the single Admin account.

    WHY : requirement - the database must be created programmatically (not by
          hand in DB Browser) and exactly one Admin must exist; there is no
          admin registration page.
    HOW : db.create_all() creates any missing tables from the model classes
          (existing tables/data are untouched). Then, only if no admin exists,
          insert one -> calling this on every start-up is safe.
    """
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(role="admin").first():
            db.session.add(User(
                name="Admin", email="admin@tma.local", phone="0000000000",
                password_hash=generate_password_hash("admin123"), role="admin", status="Active",
            ))
            db.session.commit()
