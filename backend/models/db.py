"""WHAT: the single shared SQLAlchemy object.
WHY : every model and route must use the SAME `db` (same connection/session);
      putting it in its own file avoids circular imports between model files.
HOW : created here without an app; app.py later calls db.init_app(app).
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
