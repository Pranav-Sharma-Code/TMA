from datetime import date

from .db import db


class Booking(db.Model):
    """WHAT: one trekker's booking for one trek.

    WHY : links User and Trek (many-to-many with extra data: date + status) and
          keeps history - rows are never deleted, only their status changes.
    HOW : status Booked -> Cancelled (by trekker) or Booked -> Completed (when
          staff complete the trek). `user` and `trek` relationships let code write
          booking.trek.name instead of running a second query.
    """
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("trek.id"), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    status = db.Column(db.String(12), nullable=False, default="Booked")  # Booked | Cancelled | Completed
    user = db.relationship("User")
    trek = db.relationship("Trek")

    # Unique only among rows with status='Booked' (partial index): a cancelled
    # booking doesn't stop the user from booking the same trek again.
    # WHY in the DB too: even if two requests slip past the code check at the same
    # moment, the database refuses the second active booking.
    __table_args__ = (
        db.Index("one_active_booking", "user_id", "trek_id", unique=True,
                 sqlite_where=db.text("status = 'Booked'")),
    )
