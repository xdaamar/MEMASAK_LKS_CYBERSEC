#!/usr/bin/env bash
# Verifikasi setup dari salinan bersih (tanpa node_modules, frontend/dist, data, .venv).
# Menjalankan scripts/setup.sh, menyalakan scripts/run.sh di port loopback acak
# dengan data dir sementara, lalu memeriksa health, SPA, 30 challenge, dan tidak ada flag bocor.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source "$ROOT/scripts/env.sh"

WORK="$(mktemp -d "${TMPDIR:-/tmp}/lks-clean-setup-XXXXXX")"
SERVER_PID=""
SERVER_LOG="$WORK/server.log"

cleanup() {
  if [ -n "$SERVER_PID" ] && kill -0 "$SERVER_PID" 2>/dev/null; then
    kill "$SERVER_PID" 2>/dev/null || true
    for _ in $(seq 1 50); do
      kill -0 "$SERVER_PID" 2>/dev/null || break
      sleep 0.1
    done
  fi
  rm -rf "$WORK"
}
trap cleanup EXIT

echo "Menyalin working tree ke $WORK (tanpa dependensi/artefak build)..."
tar -C "$ROOT" \
  --exclude='./.git' \
  --exclude='./node_modules' \
  --exclude='./frontend/node_modules' \
  --exclude='./frontend/dist' \
  --exclude='./data' \
  --exclude='./.venv' \
  --exclude='./.pytest_cache' \
  --exclude='./test-results' \
  --exclude='__pycache__' \
  -cf - . | tar -xf - -C "$WORK"
mkdir -p "$WORK/data"

PORT="$("$PYTHON_BIN" - <<'PY'
import socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind(("127.0.0.1", 0))
    print(s.getsockname()[1])
PY
)"
echo "Port loopback acak untuk verifikasi: $PORT"

echo
echo "== [1/3] bash scripts/setup.sh pada salinan bersih =="
(
  cd "$WORK"
  LKS_DATA_DIR="$WORK/data_clean" bash scripts/setup.sh
)

echo
echo "== [2/3] bash scripts/run.sh (background) =="
(
  cd "$WORK"
  export LKS_DATA_DIR="$WORK/data_clean"
  export LKS_PORT="$PORT"
  export LKS_FLAG_SECRET="verify-clean-setup-secret-belajar-memasak-2026"
  exec bash scripts/run.sh
) >"$SERVER_LOG" 2>&1 &
SERVER_PID=$!

echo "== [3/3] Pemeriksaan runtime =="
if ! BASE="http://127.0.0.1:$PORT" CLEAN_WORK="$WORK" SERVER_PID="$SERVER_PID" SERVER_LOG="$SERVER_LOG" "$PYTHON_BIN" - <<'PY'
import json
import os
import re
import sys
import time
import urllib.request

base = os.environ["BASE"]
pid = int(os.environ["SERVER_PID"])
log_path = os.environ["SERVER_LOG"]
clean_work = os.environ["CLEAN_WORK"]


def alive() -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def fetch(path: str):
    with urllib.request.urlopen(base + path, timeout=10) as resp:
        return resp.status, resp.read().decode("utf-8")


deadline = time.time() + 150
last_error = None
while time.time() < deadline:
    if not alive():
        print("Server berhenti sebelum siap. Log:")
        print(open(log_path, encoding="utf-8", errors="replace").read()[-3000:])
        sys.exit(1)
    try:
        status, body = fetch("/api/health")
        if status == 200 and json.loads(body).get("status") == "ok":
            break
    except Exception as exc:  # server belum siap
        last_error = exc
    time.sleep(0.3)
else:
    print(f"Server tidak sehat dalam 150 detik: {last_error}")
    print(open(log_path, encoding="utf-8", errors="replace").read()[-3000:])
    sys.exit(1)

checks = 0


def ok(cond: bool, msg: str) -> None:
    global checks
    checks += 1
    if not cond:
        print(f"GAGAL: {msg}")
        sys.exit(1)


status, index = fetch("/")
ok(status == 200 and "Dapur LKS" in index and '<div id="root">' in index, "SPA index tidak tersaji dengan benar")
for route in ("/katalog", "/rencana", "/skill", "/review", "/referensi", "/challenge/06-web-sqli-login"):
    code, html = fetch(route)
    ok(code == 200 and '<div id="root">' in html, f"fallback SPA {route} gagal")

status, raw = fetch("/api/challenges")
listing = json.loads(raw)
ok(status == 200 and listing["total"] == 30 and len(listing["items"]) == 30, "katalog API bukan 30 challenge")
ok({i["runtime"]["type"] for i in listing["items"]} == {"artifact", "service", "binary", "guided"}, "runtime types tidak lengkap")

status, raw = fetch("/api/challenges/27-boot2root-linux-cron")
guided = json.loads(raw)
ok(guided["runtime"]["type"] == "guided" and guided["runtime"]["vm_optional"] is True, "metadata guided 27 tidak jujur")
ok(guided["hints"] == [] and guided["debrief_md"] is None, "hint/debrief terkunci bocor lewat API publik")

probe = {}
for path in (
    "/api/health", "/api/meta", "/api/challenges", "/api/dashboard", "/api/plan",
    "/api/skills", "/api/review", "/api/resources", "/api/challenges/27-boot2root-linux-cron",
    "/api/challenges/06-web-sqli-login", "/api/challenges/27-boot2root-linux-cron/attempts",
):
    code, body = fetch(path)
    ok(code == 200, f"GET {path} -> {code}")
    probe[path] = body
blob = "\n".join(probe.values())
ok(re.search(r"LKS\{[0-9a-f]{24}\}", blob) is None, "flag berformat LKS{24 hex} bocor di API publik")
vault = open(os.path.join(clean_work, "data_clean", "flags.json"), encoding="utf-8").read()
ok("HMAC-SHA256" in vault and len(json.loads(vault)["challenges"]) == 30, "vault flag tidak lengkap")
ok(oct(os.stat(os.path.join(clean_work, "data_clean", "flags.json")).st_mode & 0o777) == "0o600", "mode vault bukan 0600")
print(f"Pemeriksaan runtime lulus: {checks} assertion (SPA, 30 challenge, guided honest, API tanpa flag leak, vault 0600).")
PY
then
  echo "--- log server ---" >&2
  tail -40 "$SERVER_LOG" >&2 || true
  exit 1
fi

# Hentikan server yang kita mulai (PID terverifikasi milik child ini) dan pastikan port tertutup.
if kill -0 "$SERVER_PID" 2>/dev/null; then
  kill "$SERVER_PID" 2>/dev/null || true
fi
for _ in $(seq 1 60); do
  kill -0 "$SERVER_PID" 2>/dev/null || break
  sleep 0.1
done
if kill -0 "$SERVER_PID" 2>/dev/null; then
  echo "ERROR: server verifikasi tidak berhenti setelah SIGTERM." >&2
  exit 1
fi
SERVER_PID=""
if "$PYTHON_BIN" - "$PORT" <<'PY'
import socket
import sys

port = int(sys.argv[1])
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.settimeout(1)
    if s.connect_ex(("127.0.0.1", port)) == 0:
        sys.exit(1)
PY
then
  echo "Port $PORT tertutup kembali setelah server dihentikan."
else
  echo "ERROR: port $PORT masih terbuka setelah server dihentikan." >&2
  exit 1
fi

echo
echo "VERIFIKASI CLEAN SETUP LULUS."
