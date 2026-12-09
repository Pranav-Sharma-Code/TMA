"""CSV export endpoints (trekker).

WHAT: start an export job, check its progress, download the finished file.
WHY : requirement - export must run as an asynchronous (background) job and
      alert the user when ready, so the web request never waits for slow work.
HOW : Flask puts a job on the Celery queue (in Redis) and returns a job id at
      once; the Vue page polls the status URL every 2 s until it is done.
"""
from flask import Blueprint, jsonify, send_from_directory

from routes.auth import role_required, current_user
from tasks.jobs import export_csv, celery, queue, EXPORT_DIR

bp = Blueprint("export", __name__, url_prefix="/api/user")


@bp.post("/export")
@role_required("user")
def start():
    """WHAT: queue a CSV export for the logged-in trekker.
    HOW : queue() puts the job in Redis and returns immediately.
          202 = accepted, still processing; 503 = Redis is not running."""
    job = queue(export_csv, current_user().id)
    if not job:
        return jsonify(error="Export service is unavailable right now (is Docker/Redis running?)"), 503
    return jsonify(job_id=job.id), 202


@bp.get("/export/<job_id>")
@role_required("user")
def status(job_id):
    """WHAT: report a job's state: pending / done / failed.
    HOW : Celery stores job state in Redis; AsyncResult reads it. When done, the
          task's return value is the file name, which we turn into a download URL."""
    r = celery.AsyncResult(job_id)
    if r.state == "SUCCESS":
        return jsonify(status="done", url=f"/api/user/export/file/{r.result}")
    if r.state == "FAILURE":
        return jsonify(status="failed")
    return jsonify(status="pending")


@bp.get("/export/file/<name>")
@role_required("user")
def download(name):
    """WHAT: send the finished CSV file.
    WHY : the name check stops one user downloading another user's history
          (and blocks paths like ../../secret)."""
    if name != f"user_{current_user().id}.csv":
        return jsonify(error="Not allowed"), 403
    return send_from_directory(EXPORT_DIR, name, as_attachment=True)
