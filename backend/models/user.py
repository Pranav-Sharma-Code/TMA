from .db import db


class User(db.Model):
    """WHAT: one table for every account - Admin, Trek Staff and Trekker.

    WHY : the requirement asks for a unified user model. One table means one
          login system; the `role` column decides what each person may do.
    HOW : `role` = admin | staff | user, `status` = Active | Inactive | Blacklisted.
          Login and every protected route check both columns.
    """
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)  # unique -> no duplicate accounts
    phone = db.Column(db.String(15))
    password_hash = db.Column(db.String(255), nullable=False)       # never store plain passwords
    role = db.Column(db.String(10), nullable=False)                 # admin | staff | user
    status = db.Column(db.String(12), nullable=False, default="Active")  # Active | Inactive | Blacklisted
