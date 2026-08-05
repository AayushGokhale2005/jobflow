#!/usr/bin/env bash
# Expose JobFlow on this computer via Cloudflare free Quick Tunnel.
# No Cloudflare account, DNS, or paid hosting required.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PORT="${JOBFLOW_PORT:-3000}"
TARGET_URL="${JOBFLOW_TUNNEL_TARGET:-http://localhost:${PORT}}"

echo "==> JobFlow · Cloudflare free access"
echo "    Target: ${TARGET_URL}"
echo "    Paste your Ollama Cloud API key in Settings after you open the URL."
echo

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  if [[ "${1:-}" == "--docker" ]] || [[ "${1:-}" == "docker" ]]; then
    echo "==> Starting stack + Cloudflare tunnel (docker compose --profile tunnel)"
    echo "    Watch the 'tunnel' service logs for your https://*.trycloudflare.com URL."
    exec docker compose --profile tunnel up --build
  fi
fi

if ! command -v cloudflared >/dev/null 2>&1; then
  echo "cloudflared not found. Install options:"
  echo "  • macOS:  brew install cloudflare/cloudflare/cloudflared"
  echo "  • Linux:  https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/"
  echo "  • Or run: ./scripts/access-via-cloudflare.sh --docker"
  exit 1
fi

echo "==> Starting free Quick Tunnel (Ctrl+C to stop)"
echo "    Open the https://*.trycloudflare.com URL printed below."
exec cloudflared tunnel --url "${TARGET_URL}"
