#!/usr/bin/env bash
# Start a free Cloudflare Quick Tunnel and point JobFlow auth at it.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
PORT="${JOBFLOW_PORT:-3000}"
TARGET_URL="${JOBFLOW_TUNNEL_TARGET:-http://127.0.0.1:${PORT}}"
LOG="${CLOUDFLARED_LOG:-/tmp/jobflow-cloudflared.log}"

if ! command -v cloudflared >/dev/null 2>&1; then
  echo "Install cloudflared first: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/"
  exit 1
fi

echo "==> Starting Cloudflare Quick Tunnel → ${TARGET_URL}"
rm -f "$LOG"
cloudflared tunnel --url "$TARGET_URL" 2>&1 | tee "$LOG" &
CF_PID=$!

cleanup() { kill "$CF_PID" 2>/dev/null || true; }
trap cleanup EXIT

URL=""
for _ in $(seq 1 45); do
  URL=$(grep -Eo 'https://[a-zA-Z0-9-]+\.trycloudflare\.com' "$LOG" 2>/dev/null | head -1 || true)
  [[ -n "$URL" ]] && break
  sleep 1
done

if [[ -z "$URL" ]]; then
  echo "Failed to get trycloudflare.com URL. See $LOG"
  exit 1
fi

REDIRECT="${URL}/backend/api/v1/auth/workos/callback"

# Patch local .env public URLs (secrets unchanged)
if [[ -f .env ]]; then
  python3 - "$URL" "$REDIRECT" <<'PY'
import sys
from pathlib import Path
url, redirect = sys.argv[1], sys.argv[2]
path = Path(".env")
text = path.read_text()
updates = {
    "FRONTEND_URL": url,
    "BACKEND_URL": url,
    "ALLOWED_ORIGINS": f"{url},http://localhost:3000,http://127.0.0.1:3000",
    "WORKOS_REDIRECT_URI": redirect,
    "GOOGLE_REDIRECT_URI": f"{url}/backend/api/v1/auth/google/callback",
    "GMAIL_REDIRECT_URI": f"{url}/backend/api/v1/gmail/callback",
}
lines, done = [], set()
for line in text.splitlines():
    for k, v in updates.items():
        if line.startswith(f"{k}=") or line.startswith(f"{k} ="):
            lines.append(f"{k}={v}")
            done.add(k)
            break
    else:
        lines.append(line)
for k, v in updates.items():
    if k not in done:
        lines.append(f"{k}={v}")
path.write_text("\n".join(lines) + "\n")
print("Updated .env public URLs for tunnel")
PY
fi

cat <<EOF

========================================
JobFlow Cloudflare link
========================================
App:      ${URL}
Login:    ${URL}/login
WorkOS redirect URI (add in Dashboard → Applications → Redirects):
          ${REDIRECT}

Steps to finish:
1. WorkOS Dashboard → enable Google OAuth for this environment
2. Add the redirect URI above (exact match)
3. Restart the JobFlow API so it reloads .env
4. Open ${URL}/login → Continue with Google
5. Settings → paste your Ollama Cloud API key

Ctrl+C stops the tunnel (Quick Tunnel URLs change next time).
========================================

EOF

wait "$CF_PID"
