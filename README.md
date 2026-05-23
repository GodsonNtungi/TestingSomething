# AI Meta Ad Agent

A Django + React app that takes an ad (image, copy, link, budget) plus a
free-text audience description, asks an OpenAI model to choose Meta Marketing
API settings, and posts the ad live on Facebook + Instagram.

> Ads are created with status `ACTIVE` and start spending immediately when
> mock mode is off.

## Deploy free on Render

1. Push this repo to GitHub (already pushed if you're reading this on
   the `claude/repo-overview-Ocnos` branch).
2. Go to https://dashboard.render.com → **New +** → **Blueprint**.
3. Connect your GitHub account and pick this repo.
4. Render detects `render.yaml` and creates the `ad-agent` web service on
   the free plan. Click **Apply**.
5. First build takes ~5 minutes (installs Python + Node, builds React,
   runs migrations).
6. When status turns green, open the `.onrender.com` URL. The app loads
   with **mock mode on** — you can post a fake ad and see the AI plan
   without any credentials.

To go live for real, edit the service's **Environment** tab on Render:
- Set `MOCK_MODE` to `False`
- Add `OPENAI_API_KEY`, `META_ACCESS_TOKEN`, `META_AD_ACCOUNT_ID`,
  `META_PAGE_ID`

Render's free tier sleeps after 15 min of inactivity; the next request
takes ~30s to wake it.

## Local development

Two terminals (uses the Vite dev server with hot reload):

```bash
# Terminal 1 — backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # optional: leave MOCK_MODE=True to skip creds
python manage.py migrate
MOCK_MODE=True python manage.py runserver 8000

# Terminal 2 — frontend
cd frontend
npm install
npm run dev                   # opens http://localhost:5173
```

Or build the React bundle and let Django serve everything from one port
(matches the Render setup):

```bash
cd frontend && npm install && npm run build && cd ..
cd backend && MOCK_MODE=True python manage.py runserver 8000
# open http://localhost:8000
```

## Layout

```
backend/        Django + DRF API
  adagent/      project (settings, urls, wsgi)
  ads/          app
    services/   ai_planner.py, meta_client.py
frontend/       Vite + React dashboard
render.yaml     Render Blueprint
build.sh        Render build script (installs deps + builds React)
```

## API

- `GET  /api/health/`    — reports mock_mode + whether OpenAI/Meta creds
  are present.
- `POST /api/create-ad/` — multipart form: `image`, `headline`,
  `primary_text`, `link_url`, `daily_budget`, `target`. Returns
  `{ plan, result }` on success.

## Env vars

| Var | Required | Notes |
| --- | --- | --- |
| `MOCK_MODE` | no (default False) | Set `True` to skip real OpenAI + Meta calls. |
| `OPENAI_API_KEY` | when not mocked | https://platform.openai.com/api-keys |
| `OPENAI_MODEL` | no | Defaults to `gpt-4o`. |
| `META_ACCESS_TOKEN` | when not mocked | Long-lived Marketing API token. |
| `META_AD_ACCOUNT_ID` | when not mocked | e.g. `act_1234567890`. |
| `META_PAGE_ID` | when not mocked | Facebook Page the ads run from. |
| `DJANGO_SECRET_KEY` | recommended | Auto-generated on Render. |
| `DJANGO_DEBUG` | no (default True) | Set `False` in production. |
| `DJANGO_ALLOWED_HOSTS` | prod | e.g. `.onrender.com`. |
