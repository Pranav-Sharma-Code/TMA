from . import db


class Trek(db.Model):
    """
    WHAT: a trekking event that trekkers can book.

    WHY : central entity of the app - admin creates it, staff manage it,
          trekkers book it.
    HOW : status moves Pending -> Approved -> Open <-> Closed -> Completed.
          `slots` is total capacity; `available_slots` is what is left and is
          decreased by each booking. Storing it lets booking take a slot with ONE
          atomic UPDATE (see routes/user.py book()).
          `staff_id` is a foreign key to the User (role=staff) who manages it.
    """
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), nullable=False)
    difficulty = db.Column(db.String(10), nullable=False)           # Easy | Moderate | Hard
    duration = db.Column(db.Integer, nullable=False)                # days
    slots = db.Column(db.Integer, nullable=False)                   # total capacity
    available_slots = db.Column(db.Integer, nullable=False)         # what is left; booking decrements it
    status = db.Column(db.String(12), nullable=False, default="Pending")
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey("user.id"))      # foreign key -> User
    staff = db.relationship("User")                                 # lets code write trek.staff.name

    # Database-level safety net: slots can never go below zero, even if code has a bug.
    __table_args__ = (db.CheckConstraint("available_slots >= 0", name="slots_not_negative"),)
