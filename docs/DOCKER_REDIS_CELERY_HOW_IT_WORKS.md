# How Docker, Redis and Celery Connect in TMA (an essay, step by step)

This document explains *how the connection actually works* — the mechanics behind
the three moving parts (Docker, Redis, Celery) and how a single Python
configuration value ties them all to the Flask app. For install/run commands
and a troubleshooting table, see `DOCKER_REDIS_GUIDE.md` in the project root;
this file is the "why does this work" companion to that "how do I run it" guide.

## The problem these three pieces solve

A normal Flask request must finish quickly: the browser is waiting. But two
things in this project cannot finish quickly — writing a CSV file row by row,
and scanning every booking every day to send reminders. If Flask did that work
inside the request, the trekker's browser would hang for seconds, and a daily
job has no request to run inside at all; nobody is clicking anything at 8 AM.
Separately, the trek list is read on almost every page view but changes
rarely, so re-querying SQLite for it every single time is wasted work.

Celery solves the first problem (run slow or scheduled work *outside* the web
request, in its own process). Redis solves the second (keep a fast, temporary
copy of data in memory) and, at the same time, acts as the mailbox Celery uses
to hand work from Flask to the worker. Docker is simply the easiest way to get
a Redis server running on a Windows laptop without installing it by hand.
None of the project's own code runs inside Docker — only Redis does.

## Step 1 — Docker starts a Redis server as a container

`docker run -d --name tma-redis -p 6379:6379 redis:7-alpine` downloads the
official Redis image once, then starts it as a background process (`-d`)
reachable at `localhost:6379` on the host machine — the same port Redis would
use if it were installed natively. From Flask's point of view there is no
difference between "Redis running in Docker" and "Redis installed directly":
both are just a TCP server answering on port 6379. Docker's only job here is
packaging and isolation; it ends at that TCP socket.

## Step 2 — One URL is the single source of truth

`backend/config/settings.py` reads one setting:

```python
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
```

Every other piece of code that needs Redis — the cache helper and the Celery
app — reads `Config.REDIS_URL` instead of hard-coding a host and port. That is
the entire "connection": a connection string, read once, passed to two
different clients that use it for two different purposes.

## Step 3 — Redis as a cache (`services/cache.py`)

1. The first time any code calls `cache_get`, `cache_set` or `cache_invalidate`,
   `_redis()` lazily creates **one** shared `redis.Redis.from_url(...)` client
   and keeps it in a module-level variable, because opening a TCP connection
   on every request would be wasteful.
2. `cached("treks:open", loader, ttl)` is the pattern every read uses: ask
   Redis for the key; if it is there, return it immediately (`GET`); if not,
   call `loader()` — a normal SQLAlchemy query — and store the result with
   `SETEX key ttl value` so Redis deletes it by itself once `CACHE_TTL_SECONDS`
   passes.
3. Whenever a trek, its status or its slots change, the route that made the
   change calls `cache_invalidate("treks:open")`. The next read then misses,
   rebuilds from SQLite, and re-caches — so the cache is never more than one
   write away from being thrown out.
4. Every function is wrapped in `try/except redis.RedisError: return None` (or
   `pass`). This is deliberate "fail open": if Docker/Redis is not running,
   every cache call quietly does nothing and the app still works, just slower
   — it falls straight through to SQLite. This is also why the booking route
   never trusts the cache: a stale cached slot count must never be allowed to
   authorise a booking, so `book()` always re-reads and re-decrements slots
   directly in the database, inside one atomic `UPDATE`.

## Step 4 — Redis as Celery's broker (`tasks/jobs.py`)

```python
celery = Celery("tma", broker=Config.REDIS_URL, backend=Config.REDIS_URL)
```

The same Redis instance is reused for a second, unrelated purpose: Celery
calls the thing that stores queued work the **broker**, and the thing that
stores a job's result/status the **backend** — here both happen to be the same
Redis URL, just different internal key namespaces that the Celery library
manages for us.

Step by step, a CSV export request flows like this:

1. The trekker clicks **Export history (CSV)**. Vue calls
   `POST /api/user/export`.
2. `routes/export.py`'s `start()` calls `export_csv.delay(current_user().id)`.
   `.delay(...)` does **not** run the function — it serialises the function
   name and its argument into a message and pushes that message onto a Redis
   list (the queue). This call returns almost instantly.
3. Flask immediately responds `202 {job_id: "..."}` — the web request is over.
   The browser is never blocked waiting for the CSV to be built.
4. A **separate OS process**, the Celery worker (started with
   `celery -A tasks.jobs.celery worker`), is continuously watching that same
   Redis queue (`BLPOP`-style polling under the hood). It picks the message up,
   decodes it, and calls the real `export_csv(user_id)` function body — which
   builds its own Flask app (`_app()`), queries `Booking`, and writes the CSV
   file to `instance/exports/`.
5. When the task finishes, Celery writes the result (success + return value,
   or failure) back into Redis under a key tied to the job id — this is the
   "backend" half of the same Redis connection.
6. Meanwhile, the Vue page polls `GET /api/user/export/<job_id>` every couple
   of seconds. That route calls `celery.AsyncResult(job_id)`, which is just a
   `GET` on that result key in Redis. `state == "SUCCESS"` means the file name
   is in the result; the route turns that into a download URL.

The worker process and the Flask process never talk to each other directly —
they only ever read and write the same Redis instance. That is the entire
meaning of "Redis is the mailbox between Flask and the worker."

## Step 5 — Celery beat: the same mailbox, filled on a clock

`celery -A tasks.jobs.celery beat` is a second, optional process whose only
job is to look at `celery.conf.beat_schedule` (a `crontab`, e.g.
`hour=8, minute=0` for daily reminders, `day_of_month=1` for the monthly
report) and, when the clock matches, do exactly what step 2 above did: push a
task message onto the Redis queue, as if a web request had called `.delay()`.
From the worker's point of view there is no difference between a task queued
by a user clicking a button and one queued by beat's clock — both arrive as
the same kind of message in the same Redis list.

## Putting it all together

```
Docker container "tma-redis"  (just a TCP server on :6379)
        ^                          ^
        | REDIS_URL                | REDIS_URL
        |                          |
   Flask process               Celery worker process  <-- Celery beat process
   (web requests,                (runs export_csv,        (queues scheduled
    cache reads/writes)           send_reminders,           tasks on time)
                                   monthly_report)
```

Three independent OS processes (Flask, worker, beat), one shared piece of
state (Redis), two unrelated uses of it (cache, job queue). Docker's only
contribution is making that one shared piece of state trivial to start and
stop on a development machine — which is also why, if Docker is unavailable,
substituting Memurai (a native Windows Redis-compatible server on the same
port) changes nothing else in this picture.
