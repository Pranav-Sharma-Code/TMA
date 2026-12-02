"""Models package.

WHAT: re-exports everything from the separate model files.
WHY : other code can simply write `from models import db, User, Trek, Booking, init_db`
      without knowing which file each class lives in.
HOW : each model is in its own file (user.py, trek.py, booking.py); this file
      imports them so they are registered with SQLAlchemy before create_all().
"""
from .db import db
from .user import User
from .trek import Trek
from .booking import Booking
from .setup import init_db
