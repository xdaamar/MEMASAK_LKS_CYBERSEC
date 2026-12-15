#!/usr/bin/env bash
# Setup satu perintah untuk Dapur LKS (BELAJAR_MEMASAK_LKS_CYBER).
# - Memastikan dependensi Python tersedia (pakai Python sistem bila lengkap, atau buat .venv).
# - Memasang dependensi Node (frontend + Playwright) dan membangun frontend/dist.
# - Membangun artefak 30 challenge secara deterministik dan memvalidasi paket spesifikasi.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source "$ROOT/scripts/env.sh"

PY_IMPORTS="import fastapi, uvicorn, yaml, jsonschema, flask, cryptography, scapy, PIL, requests, httpx, pytest"

echo "== [1/4] Dependensi Python =="
if ! "$PYTHON_BIN" -c "$PY_IMPORTS" >/dev/null 2>&1; then
  echo "Dependensi Python belum lengkap di $PYTHON_BIN; menyiapkan .venv lokal..."
  if [ ! -x "$ROOT/.venv/bin/python" ]; then
    python3 -m venv "$ROOT/.venv"
  fi
  "$ROOT/.venv/bin/python" -m pip install --disable-pip-version-check -r "$ROOT/requirements.txt"
  PYTHON_BIN="$ROOT/.venv/bin/python"
  export PYTHON_BIN
  if ! "$PYTHON_BIN" -c "$PY_IMPORTS" >/dev/null 2>&1; then
    echo "ERROR: dependensi Python masih belum lengkap setelah instalasi." >&2
    exit 1
  fi
fi
echo "Python OK: $("$PYTHON_BIN" --version 2>&1) ($PYTHON_BIN)"

echo "== [2/4] Dependensi Node & build frontend =="
if command -v node >/dev/null 2>&1 && command -v npm >/dev/null 2>&1; then
  NODE_MAJOR="$(node -p 'Number(process.versions.node.split(".")[0])')"
  if [ "$NODE_MAJOR" -lt 18 ]; then
    echo "ERROR: Node.js >= 18 diperlukan, ditemukan $(node --version)." >&2
    exit 1
  fi
  if [ ! -d "$ROOT/frontend/node_modules" ]; then
    npm --prefix "$ROOT/frontend" ci --no-audit --no-fund
  fi
  if [ ! -d "$ROOT/node_modules/playwright" ]; then
    npm ci --no-audit --no-fund
  fi
  npm --prefix "$ROOT/frontend" run build
  echo "Frontend OK: frontend/dist/index.html ($(node --version), npm $(npm --version))"
else
  if [ ! -f "$ROOT/frontend/dist/index.html" ]; then
    echo "ERROR: node/npm tidak ditemukan dan frontend/dist belum dibangun." >&2
    echo "Pasang Node.js >= 18 lalu jalankan ulang scripts/setup.sh." >&2
    exit 1
  fi
  echo "PERINGATAN: node/npm tidak ditemukan; memakai frontend/dist yang sudah ada (uji UI Playwright dilewati)."
fi

echo "== [3/4] Bangun artefak lab deterministik =="
BUILD_DATA_DIR="${LKS_DATA_DIR:-$ROOT/data}"
LKS_DATA_DIR="$BUILD_DATA_DIR" "$PYTHON_BIN" "$ROOT/scripts/build_labs.py"
echo "Artefak lab siap di $BUILD_DATA_DIR/build (workspace peserta dibuat saat Start lab)."

echo "== [4/4] Validasi paket spesifikasi =="
"$PYTHON_BIN" "$ROOT/tests/validate_spec_pack.py"

echo
echo "Setup selesai."
echo "Jalankan aplikasi : bash scripts/run.sh"
echo "Buka browser      : http://127.0.0.1:8000"
echo "Test backend      : $PYTHON_BIN -m pytest tests -q"
echo "Test UI Playwright: npm run test:ui   (butuh Chromium di /usr/bin/chromium atau LKS_CHROMIUM)"
echo "Screenshot        : npm run screenshots"
