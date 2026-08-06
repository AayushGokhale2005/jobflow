# JobFlow

AI-powered job search operating system. Discover roles, track applications, generate cover letters, sync Gmail, and analyze your pipeline.

## Stack

| Layer | Tech |
|-------|------|
| Frontend | Next.js 15, React 19, TypeScript, Tailwind, shadcn/ui, TanStack Query, React Hook Form |
| Backend | FastAPI, SQLAlchemy, Alembic, Pydantic |
| Data | PostgreSQL, Redis |
| Workers | Celery + Beat |
| Auth | Google/GitHub OAuth, email/password, JWT |
| AI | Ollama Cloud API (paste key in Settings) |
| Access | Cloudflare free Quick Tunnel (optional) |
| PDF | Markdown → HTML → WeasyPrint |
| Email | Gmail API OAuth2 |
| Storage | Local filesystem (dev) / S3-compatible abstraction |

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

- Frontend: http://localhost:3000  
- API docs: http://localhost:8000/docs  
- Health: http://localhost:8000/health  

### Access this computer from anywhere (Cloudflare free)

No paid hosting. One free Cloudflare Quick Tunnel exposes JobFlow on your machine
via an `https://*.trycloudflare.com` URL. No Cloudflare account required for Quick Tunnels.

```bash
# Option A — Docker (starts the full stack + tunnel)
./scripts/access-via-cloudflare.sh --docker
# Then open the https://*.trycloudflare.com URL from the tunnel service logs.

# Option B — App already running on :3000
./scripts/access-via-cloudflare.sh
```

The frontend proxies `/backend/*` to the API on this computer, so a **single** tunnel is enough.

Then open **Settings**, paste your Ollama Cloud API key, and use AI features.

### Local development (without Docker for apps)

```bash
# Postgres + Redis
docker compose up -d postgres redis

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+asyncpg://jobflow:jobflow_dev_password@localhost:5432/jobflow
export DATABASE_URL_SYNC=postgresql://jobflow:jobflow_dev_password@localhost:5432/jobflow
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# Celery (separate terminals)
celery -A app.workers.celery_app worker --loglevel=info
celery -A app.workers.celery_app beat --loglevel=info

# Frontend
cd frontend
npm install
npm run dev
```

## Features

- **Dashboard** — totals, interviews, assessments, recent apps, email activity, analytics preview  
- **Profile** — role, locations, work mode, salary, visa, links, default resume  
- **Resumes** — PDF/DOCX upload, structured parse (skills, experience, education, projects)  
- **Job discovery** — Greenhouse, Lever, Ashby, SmartRecruiters, BambooHR, Workable connectors  
- **Matching** — 0–100 score with factor explanations  
- **Applications** — table + kanban, timeline, notes  
- **Cover letters** — Ollama Cloud Markdown → HTML → PDF with preview  
- **Gmail** — OAuth sync, classification, status updates, searchable timeline  
- **Search** — PostgreSQL full-text with vector-search abstraction  
- **Analytics** — weekly volume, funnel, countries, technologies, resume success  
- **Settings** — paste your Ollama Cloud API key (encrypted); no local Ollama hosting  

## AI setup

1. Create an API key at [ollama.com/settings/keys](https://ollama.com/settings/keys)  
2. Open **Settings** in JobFlow and paste the key  
3. Generate cover letters — JobFlow calls Ollama Cloud directly  

You do not need to run or host Ollama yourself. The `OLLAMA_*` entries in `.env` are optional server-wide defaults only.

## Google login + Gmail (job emails)

**Preferred:** WorkOS SSO for Continue with Google.

Set in `.env`:

- `WORKOS_API_KEY`
- `WORKOS_CLIENT_ID`
- `WORKOS_REDIRECT_URI=http://localhost:8000/api/v1/auth/workos/callback`

In the [WorkOS Dashboard](https://dashboard.workos.com/) → Applications → Redirects, add that redirect URI. Enable the Google OAuth connection for the environment.

**Optional (Gmail job-email sync):** also set `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` and register:

- `http://localhost:8000/api/v1/gmail/callback`

Enable the Gmail API on the same Google Cloud project.

## Personal autonomous run (no Docker / no Cloudflare)

```bash
./scripts/run-personal.sh
```

Starts API, web, Celery worker, and Beat. Jobs bootstrap on API start and rediscover hourly.

## Security

- OAuth tokens encrypted at rest (Fernet-derived key)  
- API keys never returned to the client  
- Upload type/size validation  
- SlowAPI rate limiting  
- Markdown/HTML sanitized before PDF  
- RBAC-ready `role` field on users  

## Project layout

```
backend/app/
  api/v1/          REST routers
  core/            config, security, deps, DB
  models/          SQLAlchemy models
  schemas/         Pydantic schemas
  services/        business logic
  integrations/    ATS, Ollama, Gmail, storage, PDF
  workers/         Celery tasks
frontend/
  app/             Next.js App Router pages
  components/      UI + feature components
  hooks/           TanStack Query hooks
  lib/             API client + types
scripts/
  access-via-cloudflare.sh   Free Cloudflare Tunnel to this computer
```

## Tests

```bash
cd backend && pytest -q
cd frontend && npm run typecheck
```

## License

MIT
