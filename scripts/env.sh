#!/usr/bin/env bash
# Helper internal: resolve root repo, PATH Node lokal (bila ada), dan interpreter Python.
# Di-source oleh scripts/setup.sh, scripts/run.sh, scripts/verify_clean_setup.sh.

_LKS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LKS_ROOT="$_LKS_ROOT"

if [ -d "$HOME/.local/node/bin" ]; then
  case ":$PATH:" in
    *":$HOME/.local/node/bin:"*) ;;
    *) export PATH="$HOME/.local/node/bin:$PATH" ;;
  esac
fi

_lks_python_ok() {
  "$1" -c "import fastapi, uvicorn, yaml, jsonschema, flask, cryptography, scapy, PIL, requests, httpx, pytest" >/dev/null 2>&1
}

if [ -n "${LKS_PYTHON:-}" ]; then
  PYTHON_BIN="$LKS_PYTHON"
elif [ -x "$LKS_ROOT/.venv/bin/python" ] && _lks_python_ok "$LKS_ROOT/.venv/bin/python"; then
  PYTHON_BIN="$LKS_ROOT/.venv/bin/python"
elif _lks_python_ok python3; then
  PYTHON_BIN="python3"
else
  # Biarkan setup.sh yang membuat .venv; arahkan ke sana agar pesan errornya jelas.
  PYTHON_BIN="$LKS_ROOT/.venv/bin/python"
fi
export PYTHON_BIN
