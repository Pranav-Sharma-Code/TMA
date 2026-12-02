"""Entry point of the backend.

WHAT: builds the Flask application and starts the API server on port 5000.
WHY : one place that connects config, database, login (JWT) and all route files.
HOW : "app factory" pattern -> create_app() builds a fresh app each time it is
      called (tests call it with a temporary database, normal runs use the real one).
"""
import sys
from pathlib import Path

# WHY: lets `python backend/app.py` work from the project root, because our
# imports (config, models, routes...) are relative to this backend folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from config.settings import Config
from models import db, init_db


def create_app(config=Config):
    """WHAT: create and configure the Flask app.

    WHY : keeping setup inside a function means tests can build an app with a
          different config (temporary DB) without touching the real database.
    HOW : 1. load settings  2. allow the Vue dev server to call us (CORS)
          3. connect SQLAlchemy  4. enable JWT tokens  5. register every route file
          6. create tables + the single Admin.
    """
    app = Flask(__name__)
    app.config.from_object(config)
    CORS(app)                 # browser would otherwise block calls from :5173 to :5000
    db.init_app(app)          # binds the shared `db` object to this app
    JWTManager(app)           # reads JWT_SECRET_KEY and handles token signing/checking

    # Each route file defines a Blueprint `bp` (a group of URLs); attach them all.
    from routes import auth, admin, staff, user, export
    for m in (auth, admin, staff, user, export):
        app.register_blueprint(m.bp)

    init_db(app)   # create tables + seed admin (safe to call repeatedly)

    @app.get("/api/health")
    def health():
        """WHAT: tiny endpoint that returns ok. WHY: quick check that the server is up."""
        return jsonify(status="ok")

    return app


if __name__ == "__main__":
    # debug=True -> auto-reload on code change + detailed errors (development only)
    create_app().run(debug=True, port=5000)
