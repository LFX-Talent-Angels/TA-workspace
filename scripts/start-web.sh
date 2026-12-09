#!/usr/bin/env bash
# Starts Neo4j, the TA-agents API and the web app together. Ctrl+C stops the API and the app.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"

for port in 8000 5173; do
  if pids=$(lsof -tiTCP:$port -sTCP:LISTEN); then
    echo "Port $port is already in use, probably by an earlier run. Stop it with:"
    echo "  kill -9 $(echo $pids)"
    exit 1
  fi
done

docker start ta-neo4j >/dev/null || { echo "Could not start Neo4j. Is Docker running?"; exit 1; }

cd "$root/TA-agents"
# TA_AUTH_MODE=local gives the app profiles: a saved chat list, delete, and "Your memory".
TA_AUTH_MODE=local TA_JOBS_ENABLED=1 TA_JOBS_ALLOW_MODEL=1 TA_SETTINGS_ENABLED=1 TA_CORS_ORIGINS=http://localhost:5173 \
  uv run uvicorn talent_angels.api.app:app --port 8000 --log-level warning &
api=$!
trap 'kill $api 2>/dev/null || true; wait $api 2>/dev/null || true' EXIT

echo "Waiting for the engine and the graph..."
for _ in $(seq 90); do
  curl -s http://127.0.0.1:8000/v1/health 2>/dev/null | grep -q '"neo4j_reachable":true' && break
  kill -0 $api 2>/dev/null || { echo "The engine stopped. The reason is above."; exit 1; }
  sleep 1
done

cd "$root/TA-app"
[ -d node_modules ] || npm install
echo "Open http://localhost:5173  (Ctrl+C stops the app and the engine; Neo4j keeps running)"
# Port 5173 is checked above. Vite's own lock also trips on dead or paused leftovers.
VITE_TA_MOCK=0 npm run dev -- --bypass-lock
