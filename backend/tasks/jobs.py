"""Background jobs (Celery).

WHAT: CSV export (user-triggered), daily reminders and the monthly admin report.
WHY : slow or scheduled work must not run inside a web request. Celery runs it
      in a separate worker process; Redis is the "mailbox" between Flask and the worker.
HOW : Flask calls task.delay(...) -> message goes to Redis -> worker picks it up.
      "beat" is Celery's clock that queues the daily/monthly jobs on schedule.
Run (3 terminals, Redis running):
    python app.py
    python -m celery -A tasks.jobs.celery worker --loglevel=info -P solo      (-P solo is needed on Windows)
    python -m celery -A tasks.jobs.celery beat --loglevel=info                (scheduler for daily/monthly jobs)
"""
import csv
from datetime import date, timedelta
from pathlib import Path

from celery import Celery
from celery.schedules import crontab

from config.settings import Config

# broker = where jobs are queued; backend = where results/status are stored. Both Redis.
celery = Celery("tma", broker=Config.REDIS_URL, backend=Config.REDIS_URL)
EXPORT_DIR = Path(__file__).resolve().parents[2] / "instance" / "exports"

# Schedule for `celery beat`: crontab works like Linux cron.
celery.conf.beat_schedule = {
    "daily-reminders": {"task": "tasks.jobs.send_reminders", "schedule": crontab(hour=8, minute=0)},
    "monthly-report": {"task": "tasks.jobs.monthly_report", "schedule": crontab(day_of_month=1, hour=9, minute=0)},
}


def _app():
    """WHAT: build a Flask app inside the worker.
    WHY : the worker is a separate process; to use the database it needs its own
          Flask app context.
    HOW : imported inside the function to avoid a circular import
          (app.py -> routes/export.py -> tasks/jobs.py -> app.py)."""
    from app import create_app
    return create_app()


@celery.task(name="tasks.jobs.export_csv")
def export_csv(user_id):
    """WHAT: write one trekker's booking history to a CSV file.
    WHY : requirement - user-triggered async export with these columns.
    HOW : query the user's bookings -> csv.writer writes a header + one row per
          booking -> return the file name (Flask turns it into a download URL)."""
    from models import Booking
    with _app().app_context():
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        path = EXPORT_DIR / f"user_{user_id}.csv"
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["User ID", "Trek Name", "Location", "Booking Status", "Start Date", "End Date"])
            for b in Booking.query.filter_by(user_id=user_id).all():
                w.writerow([user_id, b.trek.name, b.trek.location, b.status, b.trek.start_date, b.trek.end_date])
        return path.name


@celery.task(name="tasks.jobs.send_reminders")
def send_reminders():
    """WHAT: remind trekkers whose trek starts in 2 days.
    WHY : requirement - daily reminder about upcoming treks.
    HOW : runs every day at 08:00 (beat) -> finds active bookings whose trek
          start_date is today+2 -> notifies each user.
    NOTE: currently prints; the requirement wants email / SMS / Google Chat."""
    from models import Booking, Trek
    with _app().app_context():
        soon = date.today() + timedelta(days=2)
        rows = Booking.query.join(Trek).filter(Booking.status == "Booked", Trek.start_date == soon).all()
        for b in rows:
            print(f"REMINDER to {b.user.email}: {b.trek.name} starts on {b.trek.start_date}")
        return len(rows)


@celery.task(name="tasks.jobs.monthly_report")
def monthly_report():
    """WHAT: monthly activity report for the Admin.
    WHY : requirement - on the 1st of each month: treks conducted, participating
          users, popular treks, as HTML.
    HOW : three aggregate queries (COUNT, COUNT DISTINCT, GROUP BY + ORDER BY
          count) -> build a small HTML page -> save it.
    NOTE: currently saved to a file; the requirement wants it emailed to the Admin."""
    from models import Booking, Trek
    from sqlalchemy import func
    from models import db
    with _app().app_context():
        done = Trek.query.filter_by(status="Completed").count()
        users = db.session.query(func.count(func.distinct(Booking.user_id))).scalar()
        popular = (db.session.query(Trek.name, func.count(Booking.id)).join(Booking)
                   .group_by(Trek.id).order_by(func.count(Booking.id).desc()).limit(3).all())
        html = f"<h1>Monthly report</h1><p>Treks completed: {done}</p><p>Participating users: {users}</p>" \
               f"<ul>{''.join(f'<li>{n} ({c})</li>' for n, c in popular)}</ul>"
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        (EXPORT_DIR / "monthly_report.html").write_text(html)
        return "ok"
