# Backend - what we use and free resources to learn it

Stack: Flask API + Flask-SQLAlchemy (SQLite) + Flask-JWT-Extended + Redis cache + Celery jobs + pytest.
Run: `python app.py` (API on :5000). Tests: `python -m pytest tests`.

## Where each thing is in this folder
| Topic | File(s) |
|---|---|
| App factory, blueprints, CORS | `app.py` |
| Settings / secrets from `.env` | `config/settings.py` |
| Database tables + seed Admin | `models/` (`user`, `trek`, `booking`, `setup`) |
| Login, register, role check | `routes/auth.py` |
| Admin / Staff / Trekker APIs | `routes/admin.py`, `routes/staff.py`, `routes/user.py` |
| CSV export endpoints | `routes/export.py` |
| Redis cache (with TTL) | `services/cache.py` |
| Background jobs + schedule | `tasks/jobs.py` |
| Automated tests | `tests/` |

## What to learn (in this order) and free YouTube search terms
Search the exact phrase on YouTube; the channels listed are free and well known.
Links are given as search terms because video URLs change and I could not verify them.

1. **Python basics** - functions, dicts, classes, `with`, f-strings.
   Search: `Python full course for beginners` (freeCodeCamp.org, Programming with Mosh).
2. **Flask** - routes, `request`, `jsonify`, Blueprints, app factory.
   Search: `Flask tutorial` (Corey Schafer - the classic series), `Flask REST API tutorial` (freeCodeCamp.org). Docs: https://flask.palletsprojects.com
3. **Databases + SQL** - tables, primary/foreign keys, joins, `UPDATE ... WHERE`, constraints, indexes.
   Search: `SQL tutorial full course` (freeCodeCamp.org), `SQLite tutorial`.
4. **SQLAlchemy / Flask-SQLAlchemy** - models, relationships, queries, `session.commit()`.
   Search: `Flask SQLAlchemy tutorial` (Corey Schafer, Pretty Printed). Docs: https://flask-sqlalchemy.palletsprojects.com
5. **Password hashing + JWT authentication** - hash vs encrypt, token flow, `Authorization: Bearer`.
   Search: `JWT authentication explained` (Web Dev Simplified), `Flask JWT Extended tutorial`. Docs: https://flask-jwt-extended.readthedocs.io
6. **Role-based access control + decorators** - how `@role_required("admin")` works.
   Search: `Python decorators explained` (Corey Schafer), `role based access control explained`.
7. **Transactions + concurrency** - why an atomic `UPDATE ... WHERE available_slots > 0` stops overbooking.
   Search: `database transactions explained`, `race condition database`, `ACID properties`.
8. **Redis caching** - key/value, TTL, cache-aside, invalidation.
   Search: `Redis crash course` (Traversy Media, freeCodeCamp.org), `Redis caching with Python`. Docs: https://redis.io/docs
9. **Celery + Redis background jobs** - `.delay()`, worker, beat schedule (crontab).
   Search: `Celery Python tutorial`, `Flask Celery Redis`, `Celery beat periodic tasks`. Docs: https://docs.celeryq.dev
   On Windows run the worker with `-P solo`.
10. **pytest + Flask test client** - fixtures, testing status codes and business rules.
   Search: `pytest tutorial` (freeCodeCamp.org, Corey Schafer), `Flask testing pytest`. Docs: https://docs.pytest.org
11. **REST API design + HTTP status codes** - 200/201/400/401/403/404/409.
   Search: `REST API explained`, `HTTP status codes explained`.

## Also useful
The official course lectures: search `IIT Madras BS MAD 2` on the IIT Madras BS Degree YouTube channel.

## Viva reminder
You must be able to explain and change every function. Know: how a token proves identity, how `role_required` re-checks the DB each request, how the atomic UPDATE prevents overbooking, why the cache is never trusted for booking, and how `.delay()` reaches the worker through Redis.
