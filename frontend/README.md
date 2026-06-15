# TaskFlow — Frontend (React + Vite)

A single-page dashboard for the TaskFlow API: sign up / log in, queue tasks,
filter them, and watch their status update live as the Celery worker processes
them in the background.

Part of the [TaskFlow monorepo](../README.md). The API lives in
[`../backend`](../backend).

---

## Tech

- **React 18** + **Vite 5**
- Plain CSS (no UI framework)
- A tiny `fetch`-based API client with JWT storage and automatic token refresh
  ([`src/api/client.js`](src/api/client.js))

## Structure

```
frontend/
├── index.html
├── vite.config.js
├── .env.example            # VITE_API_URL
├── public/_redirects       # SPA fallback for static hosts
└── src/
    ├── main.jsx
    ├── App.jsx             # auth gate + layout
    ├── styles.css
    ├── api/client.js       # API calls + token handling
    └── components/
        ├── AuthPage.jsx    # login / signup
        ├── Dashboard.jsx   # stats + form + list, polls every 3s
        ├── TaskForm.jsx    # create a task
        ├── TaskList.jsx    # list + delete
        └── StatsBar.jsx    # per-status counts
```

---

## Local development

Requires **Node 18+**. The backend should be running at the URL you set in
`VITE_API_URL` (default `http://localhost:8000`).

```bash
cd frontend
npm install
cp .env.example .env          # set VITE_API_URL if your API isn't on :8000
npm run dev                   # http://localhost:5173
```

> The backend already allows `http://localhost:5173` via CORS out of the box.

## Build for production

```bash
npm run build                 # outputs static files to dist/
npm run preview               # serve the production build locally
```

---

## Deployment

Deploy `dist/` to any static host (Render Static Site, Netlify, Vercel,
Cloudflare Pages).

- **Build command:** `npm install && npm run build`
- **Publish directory:** `dist`
- **Env var:** `VITE_API_URL` = your deployed API URL
  (e.g. `https://taskflow-api.onrender.com`)

Vite inlines `VITE_*` variables at **build time**, so changing `VITE_API_URL`
requires a rebuild/redeploy.

The included [`public/_redirects`](public/_redirects) (and the `routes` block in
the root [`render.yaml`](../render.yaml)) make the static host serve
`index.html` for any path, so client-side routing / refreshes work.

> After deploying, remember to add this site's URL to the backend's
> `CORS_ALLOWED_ORIGINS` so the API accepts requests from it.
