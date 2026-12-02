# TMA V2 - Trekking Management Application
Flask + Vue 3 + Bootstrap + SQLite + Redis/Celery.

## Setup (once)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd frontend && npm install
copy .env.example .env
```
If SQLAlchemy fails with "Application Control policy blocked": `pip install --no-binary sqlalchemy --force-reinstall --no-deps sqlalchemy`

## Run (separate terminals, Redis running)
```
python backend/app.py                                              # API  :5000
cd frontend && npm run dev                                         # UI   :5173
cd backend && celery -A tasks.jobs.celery worker -P solo --loglevel=info
cd backend && celery -A tasks.jobs.celery beat --loglevel=info
```
DB tables and the single Admin are created automatically at start-up.

## Tests
`cd backend && python -m pytest tests`

## Demo accounts
Admin: see `init_db` (change before submitting). Staff are created by Admin; trekkers self-register.
