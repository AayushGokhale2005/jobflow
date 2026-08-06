#!/usr/bin/env bash
# Personal autonomous JobFlow: API + web + Redis workers (no Cloudflare, no S3).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env — add GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET for Google login."
fi

mkdir -p storage/uploads

# Postgres assumed running locally; Redis for Celery beat/worker
if command -v redis-cli >/dev/null 2>&1; then
  redis-cli ping >/dev/null 2>&1 || redis-server --daemonize yes
fi

export $(grep -v '^#' .env | xargs -d '\n' 2>/dev/null || true)

(
  cd backend
  source .venv/bin/activate
  alembic upgrade head
  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
) &
API_PID=$!

(
  cd backend
  source .venv/bin/activate
  celery -A app.workers.celery_app worker --loglevel=info --concurrency=2
) &
WORKER_PID=$!

(
  cd backend
  source .venv/bin/activate
  celery -A app.workers.celery_app beat --loglevel=info
) &
BEAT_PID=$!

(
  cd frontend
  export NEXT_PUBLIC_API_URL=/backend/api/v1
  export BACKEND_INTERNAL_URL=http://127.0.0.1:8000
  npm run dev -- --hostname 0.0.0.0 --port 3000
) &
WEB_PID=$!

cleanup() {
  kill $API_PID $WORKER_PID $BEAT_PID $WEB_PID 2>/dev/null || true
}
trap cleanup EXIT

echo "JobFlow personal mode"
echo "  Web:  http://localhost:3000"
echo "  API:  http://localhost:8000/docs"
echo "  Jobs discover hourly via Celery Beat; bootstrap discover runs on API start."
echo "  Google login needs GOOGLE_CLIENT_ID + GOOGLE_CLIENT_SECRET in .env"
wait
