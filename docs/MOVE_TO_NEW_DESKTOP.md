# Moving This Project to Another Desktop (Easy Guide)

You zip the project folder and copy it to a new computer. Your code comes
with the zip. **Redis and Celery do NOT.** This file explains why, in easy
words, and what you need to do about it.

## Why the zip alone is not enough

Think of it like this:
- Your `backend/` and `frontend/` code = the recipe.
- **Redis** and **Celery** = two extra kitchen appliances the recipe needs.

Copying the recipe to a new kitchen doesn't copy the appliances. You have to
set them up again on the new computer, every time you move the project.

## What Redis actually is (one line)
A small, very fast program that stores temporary data in memory. This
project uses it for two jobs:
1. **Cache** - remembers the trek list for a few seconds so the database isn't hit on every click.
2. **Mailbox for Celery** - when Flask wants a background job done (like a CSV export), it drops a message in Redis; the Celery worker picks it up from there.

## What Celery actually is (one line)
A separate helper program (it runs in its own terminal, not inside Flask)
that does slow or scheduled work **outside** the web request, so the
website itself stays fast. In this project it does: CSV export, the daily
reminder, and the monthly report.

## What breaks if you forget to set these up on the new desktop

| You forgot... | What happens |
|---|---|
| Redis is not running | Browsing treks and booking still work (the app "fails open" and just reads the database instead of the cache). But CSV export, reminders, and the monthly report **cannot run at all**, because Celery needs Redis as its mailbox. |
| Celery worker is not running | Clicking "Export history" says "started" but the file never appears - nothing is listening for the job. |
| Celery beat is not running | The daily reminder and monthly report simply never fire (nobody is checking the clock). |

Nothing crashes loudly in most of these cases - it just quietly doesn't
work, which is confusing if you don't know to check. If a feature related
to export/reminders/reports stops working after moving to a new PC, this is
almost always the reason.

## Checklist after unzipping on a new desktop

1. Install Python 3.10+ and Node.js (LTS) if they aren't already on the new machine.
2. In the project folder:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   copy .env.example .env
   cd frontend && npm install
   ```
3. Get Redis running on the new machine (it is NOT part of this project - it's separate software). The exact copy-paste commands for this (Docker, or the no-Docker Memurai option) are already written out in **[DOCKER_REDIS_GUIDE.md](../DOCKER_REDIS_GUIDE.md)** - follow that file for the commands.
4. Open terminals and start, in this order:
   - Terminal 1: `python backend/app.py` (the API)
   - Terminal 2: `python -m celery -A tasks.jobs.celery worker -P solo --loglevel=info` (from inside `backend/`)
   - Terminal 3 (optional, only for scheduled jobs): `python -m celery -A tasks.jobs.celery beat --loglevel=info`
   - Terminal 4: `npm run dev` (from inside `frontend/`)
5. Test it: log in as a trekker and click "Export history (CSV)". If a file downloads, Redis + Celery are correctly connected.

## Quick way to check if Redis is actually reachable
If you're using Docker: `docker exec tma-redis redis-cli ping` should print
`PONG`. If it doesn't, Redis isn't running yet - start it before anything else.
