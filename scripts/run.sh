#!/usr/bin/env bash
# Jalankan Dapur LKS di loopback 127.0.0.1 (default port 8000).
# Variabel lingkungan opsional: LKS_PORT, LKS_DATA_DIR, LKS_FLAG_SECRET.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source "$ROOT/scripts/env.sh"

if ! "$PYTHON_BIN" -c "import fastapi, uvicorn, yaml, jsonschema, flask, cryptography, scapy, PIL, requests, httpx" >/dev/null 2>&1; then
  echo "ERROR: dependensi Python belum lengkap. Jalankan: bash scripts/setup.sh" >&2
  exit 1
fi

if [ ! -f "$ROOT/frontend/dist/index.html" ]; then
  if command -v npm >/dev/null 2>&1 && [ -d "$ROOT/frontend/node_modules" ]; then
    echo "frontend/dist belum ada; membangun frontend..."
    npm --prefix "$ROOT/frontend" run build
  else
    echo "ERROR: frontend/dist belum ada. Jalankan: bash scripts/setup.sh" >&2
    exit 1
  fi
fi

HOST="127.0.0.1" #Hard-coded loopback: aplikasi ini tidak untuk diekspos ke jaringan.
PORT="${LKS_PORT:-8000}"
case "$PORT" in
  ''|*[!0-9]*)
    echo "ERROR: LKS_PORT harus angka 1-65535." >&2
    exit 2
    ;;
esac
if [ "$PORT" -lt 1 ] || [ "$PORT" -gt 65535 ]; then
  echo "ERROR: LKS_PORT harus angka 1-65535." >&2
  exit 2
fi

export LKS_DATA_DIR="${LKS_DATA_DIR:-$ROOT/data}"
mkdir -p "$LKS_DATA_DIR"
echo "Dapur LKS berjalan di http://$HOST:$PORT"
echo "Data & artefak: $LKS_DATA_DIR (tekan Ctrl+C untuk berhenti)"
exec "$PYTHON_BIN" -m uvicorn backend.app.main:app --host "$HOST" --port "$PORT"
