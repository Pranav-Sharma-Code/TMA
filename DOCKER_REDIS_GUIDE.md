# Run CSV export on a new device (Windows, no Docker yet)

Docker is used **only to run Redis**. The project itself does not need Docker.

```
Export button -> Flask -> Redis (queue) -> Celery worker -> CSV file -> browser downloads it
```

Do Part 1 once. Do Part 2 every time you want to run the project.

---

## Part 1 - Install (once)

### 1. Install Docker Desktop
1. Open https://www.docker.com/products/docker-desktop/ and download **Docker Desktop for Windows**.
2. Run the installer, keep **Use WSL 2** ticked, click OK/Install.
3. Restart the laptop if it asks.
4. Open **Docker Desktop** and wait until it says **Engine running**. Signing in is not needed (you can skip).

If it complains about WSL: open PowerShell as Administrator, run `wsl --install`, restart.

### 2. Create the Redis container
In a normal terminal:
```
docker run -d --name tma-redis --restart unless-stopped -p 6379:6379 redis:7-alpine
docker exec tma-redis redis-cli ping
```
The second command must print `PONG`. (Needs internet the first time.)

### 3. Install the project
Install **Python 3.10+** and **Node.js LTS** first. Then, in the project folder:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
cd frontend
npm install
```

---

## Part 2 - Run (every time)

First open **Docker Desktop** and wait for **Engine running**. Redis starts by itself.
(If not: `docker start tma-redis`.)

Open 3 terminals in the project folder.

**Terminal 1 - Flask API**
```
.venv\Scripts\python backend\app.py
```

**Terminal 2 - Celery worker** (this makes the CSV)
```
cd backend
..\.venv\Scripts\python -m celery -A tasks.jobs.celery worker -P solo --loglevel=info
```
Wait for the line `ready.`

**Terminal 3 - Frontend**
```
cd frontend
npm run dev
```

Open http://localhost:5173, log in as a trekker, click **Export history (CSV)**.
Terminal 2 shows `export_csv ... succeeded` and the file `trek_history.csv` downloads.

**Optional Terminal 4** - only for the scheduled jobs (daily reminder, monthly report):
```
cd backend
..\.venv\Scripts\python -m celery -A tasks.jobs.celery beat --loglevel=info
```

---

## If something goes wrong

| Problem | Fix |
|---|---|
| Export button does nothing / error | Is Redis up? `docker exec tma-redis redis-cli ping`. Is Terminal 2 running? |
| `failed to connect to the docker API` | Docker Desktop is not open. Open it and wait. |
| `container name "/tma-redis" is already in use` | Already created: `docker start tma-redis` |
| `port is already allocated` | Another Redis is already on 6379 - use that one, skip Docker. |
| `celery` gives `Permission denied` | Use `python -m celery ...` as shown above. |
| SQLAlchemy "Application Control policy has blocked this file" | `pip install --no-binary sqlalchemy --force-reinstall --no-deps sqlalchemy` |
| Message stays "Export started" | Worker is not running (Terminal 2). |

## Cannot install Docker?
Install **Memurai Developer** (free, https://www.memurai.com/get-memurai) with Next -> Next -> Install.
It runs on port 6379 by itself, so skip Part 1 steps 1-2. Everything else is the same.

## Before the viva
Install everything and test the export at home. No installing or downloading during the viva.
