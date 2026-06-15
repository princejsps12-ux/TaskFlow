# TaskFlow — Smart Task Queue

A full-stack app where authenticated users submit tasks that are processed
**asynchronously** in the background by a Celery worker, with real-time status
tracking and an email notification on completion.

This is a **monorepo** with two deployable parts:

```
TaskFlow/
├── backend/      # Django + DRF API (PostgreSQL, Celery, Redis, JWT)
├── frontend/     # React + Vite single-page dashboard
├── render.yaml   # One-click Render Blueprint for the whole stack
└── README.md     # ← you are here
```

| Part | Stack | Docs |
| ---- | ----- | ---- |
| **Backend** | Django 5, DRF, PostgreSQL, Celery, Redis, JWT, pytest | [backend/README.md](backend/README.md) |
| **Frontend** | React 18, Vite 5 | [frontend/README.md](frontend/README.md) |

---

## What it does

- **Auth** — signup / login returning JWT access + refresh tokens.
- **Tasks** — create, list (filter by status & type), retrieve, delete; each
  task is scoped to its owner.
- **Background processing** — creating a task queues a Celery job that moves it
  `pending → processing → completed` (or `failed`), simulating real work.
- **Email notification** — a completion email is printed by the worker (console
  email backend).
- **Stats** — per-status counts for the logged-in user.
- **Live dashboard** — the React UI polls every few seconds so status changes
  appear in real time.

---

## Run it locally (quick version)

You need **Python 3.11+**, **Node 18+**, **PostgreSQL**, and **Redis**.

```bash
# 1) Backend  (see backend/README.md for full setup)
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                                    # then edit values
python manage.py migrate

# Then run THREE processes (three terminals):
redis-server                                            # or: docker run -d -p 6379:6379 redis
celery -A taskflow worker --loglevel=info --pool=solo   # drop --pool=solo on macOS/Linux
python manage.py runserver                              # API at http://localhost:8000

# 2) Frontend  (a fourth terminal)
cd frontend
npm install
cp .env.example .env                                    # VITE_API_URL=http://localhost:8000
npm run dev                                             # UI at http://localhost:5173
```

Open **http://localhost:5173**, sign up, create a task, and watch it move from
*pending* → *processing* → *completed* live (with the email printed in the
Celery terminal).

---

## Deployment

The repo is ready to deploy to **Render** (one-click Blueprint) or **Railway**.

### Option A — Render Blueprint (recommended, deploys everything at once)

1. Push this repo to GitHub.
2. In Render: **New + → Blueprint**, select the repo. Render reads
   [`render.yaml`](render.yaml) and provisions:
   - `taskflow-db` — managed PostgreSQL
   - `taskflow-redis` — managed Redis (Celery broker)
   - `taskflow-api` — Django web service (gunicorn)
   - `taskflow-worker` — Celery worker
   - `taskflow-web` — React static site
3. After the first deploy, set two URLs so the two halves can talk:
   - On **taskflow-api**: set `CORS_ALLOWED_ORIGINS` to your frontend URL
     (e.g. `https://taskflow-web.onrender.com`).
   - On **taskflow-web**: set `VITE_API_URL` to your API URL
     (e.g. `https://taskflow-api.onrender.com`) and trigger a redeploy.

`SECRET_KEY`, `DATABASE_URL`, and `REDIS_URL` are wired up automatically by the
Blueprint.

### Option B — Railway

Railway auto-detects the [`Procfile`](backend/Procfile). Create a project from
the repo, then:

1. Add a **PostgreSQL** and a **Redis** plugin (Railway injects `DATABASE_URL`
   and `REDIS_URL`).
2. Deploy the **backend** service with root directory `backend/`. Railway runs
   the `web` and `release` Procfile processes; add a second service for the
   `worker` process (start command
   `celery -A taskflow worker --loglevel=info`).
3. Set env vars on the backend: `SECRET_KEY`, `DEBUG=False`,
   `CORS_ALLOWED_ORIGINS=<your frontend url>`.
4. Deploy the **frontend** as a separate static service (root `frontend/`,
   build `npm install && npm run build`, publish `dist/`) with
   `VITE_API_URL=<your api url>`.

See [backend/README.md](backend/README.md#deployment) for the full list of
environment variables and production notes.

---

## Testing

```bash
cd backend
# SQLite — no Postgres/Redis needed (Celery dispatch is mocked):
DB_ENGINE=django.db.backends.sqlite3 pytest        # Windows: $env:DB_ENGINE=...; pytest
```

15 tests cover signup, login, token refresh, auth protection, task CRUD,
per-user scoping, filtering, and the stats endpoint.
