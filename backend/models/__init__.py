"""Models package.

WHAT: re-exports everything from the separate model files.
WHY : other code can simply write `from models import db, User, Trek, Booking, init_db`
      without knowing which file each class lives in.
HOW : each model is in its own file (user.py, trek.py, booking.py); this file
      imports them so they are registered with SQLAlchemy before create_all().
"""
from flask_sqlalchemy import SQLAlchemy

# WHAT: the single shared SQLAlchemy object; app.py later calls db.init_app(app).
# WHY : every model and route must use the SAME db (same connection/session).
# NOTE: it must stay ABOVE the imports below - those files do `from . import db`,
#       so moving it down causes a circular import error.
db = SQLAlchemy()

from .user import User
from .trek import Trek
from .booking import Booking
from .setup import init_db
