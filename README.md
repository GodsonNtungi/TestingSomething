# AI Meta Ad Agent

A Django REST API + React dashboard that takes an ad (image, copy, link, budget)
plus a free-text audience description, asks an OpenAI model to choose Meta
Marketing API settings (objective, targeting, placements, etc.), and posts the
ad live on Facebook + Instagram.

> Ads are created with status `ACTIVE` and start spending immediately.

## Layout

```
backend/   Django + DRF API
frontend/  Vite + React dashboard
```

## Backend setup

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in OPENAI_API_KEY and Meta credentials
python manage.py migrate
python manage.py runserver 8000
```

Required env vars (see `backend/.env.example`):

- `OPENAI_API_KEY` — for the targeting agent
- `META_ACCESS_TOKEN` — long-lived Marketing API token
- `META_AD_ACCOUNT_ID` — e.g. `act_1234567890`
- `META_PAGE_ID` — the Facebook Page the ads run from

## Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies `/api/*` to the Django server on
port 8000.

## API

- `GET  /api/health/`      — reports whether OpenAI + Meta creds are configured
- `POST /api/create-ad/`   — multipart form: `image`, `headline`, `primary_text`,
  `link_url`, `daily_budget`, `target`. Returns `{ plan, result }` on success.
