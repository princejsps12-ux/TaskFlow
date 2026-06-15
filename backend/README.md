# TaskFlow — Backend (Django REST API)

The backend for TaskFlow: a JWT-authenticated REST API where tasks are queued
to **Celery** and processed asynchronously, with status tracking, a stats
endpoint, and an email notification on completion.

Part of the [TaskFlow monorepo](../README.md). Frontend lives in
[`../frontend`](../frontend).

---

## Tech stack

| Concern         | Tool                                  |
| --------------- | ------------------------------------- |
| Web framework   | Django 5 + Django REST Framework      |
| Database        | PostgreSQL (via the Django ORM)       |
| Background jobs | Celery 5                              |
| Broker          | Redis                                 |
| Auth            | JWT (`djangorestframework-simplejwt`) |
| CORS            | `django-cors-headers`                 |
| Static files    | WhiteNoise                            |
| WSGI server     | Gunicorn                              |
| Testing         | `pytest` + `pytest-django`            |

---

## Project structure

```
backend/
├── manage.py
├── requirements.txt
├── Procfile               # web / worker / release process definitions
├── build.sh               # Render build script (install, collectstatic, migrate)
├── runtime.txt            # pinned Python version
├── .env.example
├── pytest.ini
├── taskflow/              # project config
│   ├── settings.py        # env-driven; DATABASE_URL / DB_* / sqlite supported
│   ├── urls.py            # routes + /api/health/
│   ├── celery.py          # Celery app bootstrap
│   └── wsgi.py / asgi.py
├── accounts/              # custom email User, signup/login/refresh
├── tasks/                 # Task model, CRUD viewset, Celery task, filters
└── tests/                 # pytest suite
```

---

## Local setup

Requires **Python 3.11+**, **PostgreSQL**, and **Redis**.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate            # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                 # then edit: set SECRET_KEY + DB creds
python manage.py migrate
python manage.py createsuperuser     # optional, for /admin
```

Generate a real secret key:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Run the three processes

```bash
# Terminal 1 — Redis
redis-server                          # or: docker run -d -p 6379:6379 redis

# Terminal 2 — Celery worker  (Windows needs --pool=solo)
celery -A taskflow worker --loglevel=info        # Windows: add --pool=solo

# Terminal 3 — Django
python manage.py runserver            # http://localhost:8000
```

---

## API reference

Base URL: `http://localhost:8000`. All `/api/tasks/...` routes require an
`Authorization: Bearer <access>` header. `task_type` ∈ `email`, `report`,
`data_processing`. `status` ∈ `pending`, `processing`, `completed`, `failed`.

| Method & path | Description |
| ------------- | ----------- |
| `POST /api/auth/signup/` | Create account → returns `user` + `tokens` |
| `POST /api/auth/login/` | Returns `access` + `refresh` |
| `POST /api/auth/refresh/` | Exchange `refresh` → new `access` |
| `GET /api/tasks/` | List own tasks (`?status=`, `?task_type=`) |
| `POST /api/tasks/` | Create + queue a task |
| `GET /api/tasks/{id}/` | Retrieve one task |
| `DELETE /api/tasks/{id}/` | Delete a task |
| `GET /api/tasks/stats/` | Per-status counts |
| `GET /api/health/` | Health check |

### Examples

```bash
# Signup
curl -X POST http://localhost:8000/api/auth/signup/ \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"Sup3rSecret!"}'

# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@example.com","password":"Sup3rSecret!"}'

ACCESS="<access token from login>"

# Create a task (auto-queued to Celery)
curl -X POST http://localhost:8000/api/tasks/ \
  -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json" \
  -d '{"title":"Monthly report","description":"May","task_type":"report"}'

# List + filter
curl "http://localhost:8000/api/tasks/?status=completed&task_type=report" \
  -H "Authorization: Bearer $ACCESS"

# Stats
curl http://localhost:8000/api/tasks/stats/ -H "Authorization: Bearer $ACCESS"
# → {"total":5,"pending":1,"processing":1,"completed":2,"failed":1}
```

---

## Testing

Runs on SQLite (no Postgres needed) and mocks Celery dispatch (no Redis needed):

```bash
# macOS / Linux
DB_ENGINE=django.db.backends.sqlite3 pytest
# Windows (PowerShell)
$env:DB_ENGINE="django.db.backends.sqlite3"; pytest
```

---

## Deployment

The backend is platform-ready for **Render** and **Railway**.

- **`Procfile`** defines three processes:
  - `release: python manage.py migrate --noinput`
  - `web: gunicorn taskflow.wsgi:application ...`
  - `worker: celery -A taskflow worker ...`
- **`build.sh`** (Render) installs deps, runs `collectstatic`, and migrates.
- **WhiteNoise** serves static files for the admin + DRF browsable API.
- **`DATABASE_URL`** and **`REDIS_URL`** are read automatically when present
  (Render/Railway set these), taking priority over the individual `DB_*` vars.
- When `DEBUG=False`, production security settings turn on automatically
  (SSL redirect, HSTS, secure cookies, proxy SSL header). Render's
  `RENDER_EXTERNAL_HOSTNAME` is auto-added to `ALLOWED_HOSTS`.

The repo root [`render.yaml`](../render.yaml) provisions the API, worker,
PostgreSQL, Redis, and the frontend in one Blueprint.

### Environment variables

| Variable | Description |
| -------- | ----------- |
| `SECRET_KEY` | Django secret (generate a strong one in prod) |
| `DEBUG` | `True` locally, `False` in production |
| `ALLOWED_HOSTS` | Comma-separated hosts (Render host auto-added) |
| `DATABASE_URL` | Full Postgres URL (preferred in prod) |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | Local Postgres |
| `DB_ENGINE` | Override backend (e.g. sqlite3 for tests) |
| `REDIS_URL` | Redis connection URL |
| `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` | Default to `REDIS_URL` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated frontend origins |
| `CSRF_TRUSTED_ORIGINS` | Optional; HTTPS origins to trust for CSRF |
| `ACCESS_TOKEN_LIFETIME_MINUTES` / `REFRESH_TOKEN_LIFETIME_DAYS` | JWT lifetimes |
| `DEFAULT_FROM_EMAIL` | "From" address on notification emails |
