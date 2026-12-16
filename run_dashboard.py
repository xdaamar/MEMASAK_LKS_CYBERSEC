"""Dashboard & Lab Runner tunggal untuk BELAJAR_MEMASAK_LKS_CYBER (cross-platform).

Jalankan dari root repo:
    python run_dashboard.py

Membuka 1 halaman dashboard di http://127.0.0.1:8000 (atau port bebas)
untuk routing ke semua 30 lab beserta tombol Start dan Stop per lab.
"""

from __future__ import annotations

import atexit
import hmac
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app import config, flags, registry  # noqa: E402
from labs import builder  # noqa: E402


class FlagPayload(BaseModel):
    flag: str


class LabController:
    """Mengelola proses lab (service/binary) dan workspace (artifact/guided) secara cross-platform."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._procs: dict[str, dict[str, Any]] = {}
        self._ready_offline: set[str] = set()

    @staticmethod
    def _free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            return int(sock.getsockname()[1])

    @staticmethod
    def workspace_dir(cid: str) -> Path:
        return config.get_data_dir() / "workspaces" / cid

    def public_dir(self, cid: str) -> Path:
        return self.workspace_dir(cid) / "public"

    def private_dir(self, cid: str) -> Path:
        return self.workspace_dir(cid) / "private"

    def logfile(self, cid: str) -> Path:
        return self.private_dir(cid) / "lab.log"

    def list_files(self, cid: str) -> list[str]:
        pub = self.public_dir(cid)
        if not pub.is_dir():
            return []
        return sorted(p.name for p in pub.iterdir() if p.is_file())

    def _prepare_workspace(self, cid: str) -> None:
        build_pub = config.get_data_dir() / "build" / cid / "public"
        ws = self.workspace_dir(cid)
        pub = self.public_dir(cid)
        priv = self.private_dir(cid)
        pub.mkdir(parents=True, exist_ok=True)
        priv.mkdir(parents=True, exist_ok=True)
        if build_pub.is_dir():
            for item in build_pub.iterdir():
                dest = pub / item.name
                if item.is_file() and not dest.exists():
                    shutil.copy2(item, dest)
        _ = ws

    def _build_env(self, cid: str, challenge: dict[str, Any], port: int) -> dict[str, str]:
        secret = config.get_flag_secret()
        flag = flags.derive_flag(cid, secret)
        runtime = challenge["runtime"]
        env = os.environ.copy()
        env.update(
            {
                "PYTHONUNBUFFERED": "1",
                "PYTHONDONTWRITEBYTECODE": "1",
                "LAB_HOST": "127.0.0.1",
                "LAB_PORT": str(port),
                "LAB_FLAG": flag,
                "LAB_CHALLENGE_ID": cid,
                "LAB_DATA_DIR": str(self.private_dir(cid)),
                "LAB_PUBLIC_DIR": str(self.public_dir(cid)),
                "LAB_WORKSPACE_DIR": str(self.workspace_dir(cid)),
                "LAB_REPO_ROOT": str(ROOT_DIR),
                "LAB_PYTHON": sys.executable,
            }
        )
        node = config.get_node_path()
        if node:
            env["LAB_NODE_BIN"] = node
        chromium = config.get_chromium_path()
        if chromium:
            env["LAB_CHROMIUM_PATH"] = chromium
        if runtime.get("binary_name"):
            env["LAB_BINARY_NAME"] = runtime["binary_name"]
        return env

    @staticmethod
    def _health_check(port: int, health_cfg: dict[str, Any] | None) -> bool:
        cfg = health_cfg or {"kind": "tcp"}
        kind = cfg.get("kind", "tcp")
        if kind == "http":
            path = cfg.get("path", "/healthz")
            url = f"http://127.0.0.1:{port}{path}"
            try:
                with urllib.request.urlopen(url, timeout=1.0) as resp:
                    return 200 <= resp.status < 400
            except (urllib.error.URLError, OSError):
                return False
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.6):
                return True
        except OSError:
            return False

    def _is_proc_alive(self, cid: str) -> bool:
        entry = self._procs.get(cid)
        if not entry:
            return False
        proc: subprocess.Popen[Any] = entry["proc"]
        if proc.poll() is not None:
            self._procs.pop(cid, None)
            return False
        return True

    def status_of(self, challenge: dict[str, Any]) -> dict[str, Any]:
        cid = challenge["id"]
        runtime = challenge["runtime"]
        rtype = runtime["type"]
        exposure = runtime["exposure"]

        with self._lock:
            alive = self._is_proc_alive(cid)
            entry = self._procs.get(cid) if alive else None
            port = entry["port"] if entry else None
            if alive and port:
                state = "running"
                running = True
                target_url = f"http://127.0.0.1:{port}" if exposure == "http" else f"tcp://127.0.0.1:{port}"
            elif cid in self._ready_offline:
                state = "ready"
                running = True
                target_url = None
            else:
                state = "stopped"
                running = False
                target_url = None

        return {
            "id": cid,
            "day": challenge.get("day", 0),
            "title": challenge.get("title", cid),
            "domain": challenge.get("domain", ""),
            "difficulty": challenge.get("difficulty", ""),
            "points": challenge.get("points", 0),
            "runtime_type": rtype,
            "exposure": exposure,
            "state": state,
            "running": running,
            "port": port,
            "target_url": target_url,
            "files": self.list_files(cid),
            "workspace": str(self.public_dir(cid)),
        }

    def list_all(self) -> list[dict[str, Any]]:
        return [self.status_of(ch) for ch in registry.ordered_challenges()]

    def start(self, cid: str) -> dict[str, Any]:
        challenge = registry.get_challenge(cid)
        runtime = challenge["runtime"]
        rtype = runtime["type"]

        with self._lock:
            if rtype in ("service", "binary") and self._is_proc_alive(cid):
                return self.status_of(challenge)

            try:
                builder.ensure_challenge_built(cid)
            except Exception as exc:
                raise HTTPException(
                    status_code=500,
                    detail=f"Gagal membangun artefak lab {cid}: {exc}",
                ) from exc

            self._prepare_workspace(cid)

            if rtype not in ("service", "binary"):
                self._ready_offline.add(cid)
                return self.status_of(challenge)

            service_rel = runtime.get("service")
            if not service_rel:
                raise HTTPException(status_code=500, detail=f"Service tidak dikonfigurasi untuk {cid}")

            service_path = (config.SERVICES_DIR / service_rel).resolve()
            if not service_path.is_file():
                raise HTTPException(status_code=500, detail=f"File service tidak ditemukan: {service_rel}")

            port = self._free_port()
            env = self._build_env(cid, challenge, port)
            log_path = self.logfile(cid)
            log_handle = log_path.open("ab")
            try:
                proc = subprocess.Popen(
                    [sys.executable, str(service_path)],
                    cwd=str(self.workspace_dir(cid)),
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=log_handle,
                    stderr=log_handle,
                )
            finally:
                log_handle.close()

            self._procs[cid] = {"proc": proc, "port": port}

        deadline = time.time() + 12.0
        healthy = False
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            if self._health_check(port, runtime.get("health")):
                healthy = True
                break
            time.sleep(0.15)

        if not healthy:
            self.stop(cid)
            tail = ""
            try:
                tail = log_path.read_text(encoding="utf-8", errors="replace")[-600:].strip()
            except OSError:
                pass
            raise HTTPException(
                status_code=500,
                detail=f"Layanan lab {cid} gagal sehat. Log: {tail or '(kosong)'}",
            )

        return self.status_of(challenge)

    def stop(self, cid: str) -> dict[str, Any]:
        challenge = registry.get_challenge(cid)
        with self._lock:
            self._ready_offline.discard(cid)
            entry = self._procs.pop(cid, None)

        if entry:
            proc: subprocess.Popen[Any] = entry["proc"]
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=4.0)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=2.0)

        return self.status_of(challenge)

    def stop_all(self) -> list[dict[str, Any]]:
        with self._lock:
            cids = list(self._procs.keys()) + list(self._ready_offline)
        for cid in set(cids):
            try:
                self.stop(cid)
            except Exception:
                pass
        return self.list_all()


controller = LabController()
atexit.register(controller.stop_all)

app = FastAPI(title="Dapur LKS — Lab Dashboard & Router")


@app.get("/api/labs")
def api_list_labs():
    return {"labs": controller.list_all()}


@app.post("/api/labs/{cid}/start")
def api_start_lab(cid: str):
    return {"lab": controller.start(cid)}


@app.post("/api/labs/{cid}/stop")
def api_stop_lab(cid: str):
    return {"lab": controller.stop(cid)}


@app.post("/api/labs/stop-all")
def api_stop_all():
    return {"labs": controller.stop_all()}


@app.get("/api/labs/{cid}/brief")
def api_lab_brief(cid: str):
    ch = registry.get_challenge(cid)
    brief_path = config.CHALLENGES_DIR / cid / "PUBLIC_BRIEF.md"
    brief_text = brief_path.read_text(encoding="utf-8") if brief_path.is_file() else "Brief tidak tersedia."
    return {
        "lab": controller.status_of(ch),
        "brief": brief_text,
    }


@app.get("/api/labs/{cid}/files/{filename}")
def api_lab_file(cid: str, filename: str):
    registry.get_challenge(cid)
    pub = controller.public_dir(cid).resolve()
    target = (pub / filename).resolve()
    if pub not in target.parents or not target.is_file():
        raise HTTPException(status_code=404, detail="File tidak ditemukan. Start lab terlebih dahulu.")
    return FileResponse(target, filename=target.name)


@app.post("/api/labs/{cid}/verify")
def api_verify_flag(cid: str, payload: FlagPayload):
    registry.get_challenge(cid)
    expected = flags.derive_flag(cid, config.get_flag_secret())
    ok = hmac.compare_digest(payload.flag.strip(), expected)
    return {"correct": ok}


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Dapur LKS — Dashboard & Lab Router</title>
  <style>
    :root {
      --bg: #0f1117;
      --surface: #181b24;
      --surface-2: #222634;
      --border: #2e3448;
      --text: #eef1f7;
      --muted: #9aa3b8;
      --accent: #f59e0b;
      --green: #22c55e;
      --red: #ef4444;
      --blue: #3b82f6;
      --purple: #a855f7;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    header {
      position: sticky;
      top: 0;
      z-index: 10;
      background: rgba(15, 17, 23, 0.92);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
      padding: 16px 24px;
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
    }
    .brand h1 { margin: 0; font-size: 1.25rem; color: var(--accent); }
    .brand p { margin: 2px 0 0; font-size: 0.85rem; color: var(--muted); }
    .controls {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }
    input[type="search"], select {
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 12px;
      font-size: 0.9rem;
    }
    button, .btn-link {
      cursor: pointer;
      border: 1px solid transparent;
      border-radius: 8px;
      padding: 8px 14px;
      font-size: 0.85rem;
      font-weight: 600;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: opacity 0.15s, transform 0.05s;
    }
    button:active { transform: translateY(1px); }
    button:disabled { opacity: 0.45; cursor: not-allowed; }
    .btn-start { background: var(--green); color: #06210f; }
    .btn-stop { background: var(--red); color: #fff; }
    .btn-open { background: var(--blue); color: #fff; }
    .btn-ghost { background: var(--surface-2); color: var(--text); border-color: var(--border); }
    main {
      max-width: 1280px;
      margin: 0 auto;
      padding: 20px 24px 48px;
    }
    .stats {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 20px;
    }
    .stat-pill {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 16px;
      font-size: 0.88rem;
      color: var(--muted);
    }
    .stat-pill strong { color: var(--text); font-size: 1.05rem; margin-right: 4px; }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
      gap: 16px;
    }
    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .card.is-running { border-color: rgba(34, 197, 94, 0.55); }
    .card-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }
    .day-tag {
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--accent);
      background: rgba(245, 158, 11, 0.12);
      padding: 3px 8px;
      border-radius: 6px;
    }
    .badge {
      font-size: 0.75rem;
      font-weight: 600;
      padding: 3px 8px;
      border-radius: 999px;
      text-transform: uppercase;
    }
    .badge-running { background: rgba(34, 197, 94, 0.18); color: #4ade80; }
    .badge-ready { background: rgba(59, 130, 246, 0.18); color: #60a5fa; }
    .badge-stopped { background: rgba(154, 163, 184, 0.14); color: var(--muted); }
    .card h2 { margin: 0; font-size: 1.02rem; }
    .meta { font-size: 0.82rem; color: var(--muted); }
    .route-box {
      background: var(--surface-2);
      border: 1px dashed var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.82rem;
      word-break: break-all;
    }
    .card-actions {
      margin-top: auto;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding-top: 6px;
    }
    .toast {
      position: fixed;
      bottom: 20px;
      right: 20px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 12px 16px;
      border-radius: 10px;
      max-width: 420px;
      display: none;
      z-index: 50;
      box-shadow: 0 10px 30px rgba(0,0,0,0.45);
    }
    dialog {
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 12px;
      max-width: 720px;
      width: 92%;
      padding: 20px;
    }
    dialog::backdrop { background: rgba(0, 0, 0, 0.65); }
    pre {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
      white-space: pre-wrap;
      font-size: 0.85rem;
      max-height: 320px;
      overflow-y: auto;
    }
    .flag-row { display: flex; gap: 8px; margin-top: 12px; }
    .flag-row input {
      flex: 1;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
    }
    .file-list { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <h1>Dapur LKS — Lab Dashboard & Router</h1>
      <p>Start, stop, dan buka rute ke semua 30 lab dari 1 halaman</p>
    </div>
    <div class="controls">
      <input id="search" type="search" placeholder="Cari lab / domain..." />
      <select id="filterRuntime">
        <option value="all">Semua Runtime</option>
        <option value="service">Web / Service (8)</option>
        <option value="artifact">Artifact Offline (17)</option>
        <option value="guided">Guided Simulator (3)</option>
        <option value="binary">Binary TCP (2)</option>
      </select>
      <button class="btn-stop" onclick="stopAll()">Stop Semua</button>
    </div>
  </header>

  <main>
    <div class="stats" id="stats"></div>
    <div class="grid" id="grid"></div>
  </main>

  <div class="toast" id="toast"></div>

  <dialog id="modal">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;">
      <h2 id="modalTitle" style="margin:0;font-size:1.1rem;">Detail Lab</h2>
      <button class="btn-ghost" onclick="document.getElementById('modal').close()">Tutup</button>
    </div>
    <p id="modalMeta" class="meta"></p>
    <div id="modalFiles" class="file-list"></div>
    <pre id="modalBrief"></pre>
    <div class="flag-row">
      <input id="flagInput" type="text" placeholder="Masukkan flag: LKS{...}" />
      <button class="btn-start" onclick="verifyFlag()">Cek Flag</button>
    </div>
    <p id="flagResult" class="meta" style="margin-top:8px;"></p>
  </dialog>

  <script>
    let allLabs = [];
    let activeModalCid = null;

    function showToast(msg, isError = false) {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.style.borderColor = isError ? 'var(--red)' : 'var(--green)';
      el.style.display = 'block';
      clearTimeout(el._timer);
      el._timer = setTimeout(() => { el.style.display = 'none'; }, 4000);
    }

    async function fetchLabs() {
      const res = await fetch('/api/labs');
      const data = await res.json();
      allLabs = data.labs || [];
      render();
    }

    async function startLab(cid) {
      showToast(`Menjalankan ${cid}...`);
      try {
        const res = await fetch(`/api/labs/${cid}/start`, { method: 'POST' });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal start lab');
        showToast(`Lab ${cid} aktif!`);
      } catch (err) {
        showToast(err.message, true);
      }
      await fetchLabs();
    }

    async function stopLab(cid) {
      try {
        const res = await fetch(`/api/labs/${cid}/stop`, { method: 'POST' });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Gagal stop lab');
        showToast(`Lab ${cid} dihentikan.`);
      } catch (err) {
        showToast(err.message, true);
      }
      await fetchLabs();
    }

    async function stopAll() {
      await fetch('/api/labs/stop-all', { method: 'POST' });
      showToast('Semua lab dihentikan.');
      await fetchLabs();
    }

    async function openDetail(cid) {
      activeModalCid = cid;
      document.getElementById('flagInput').value = '';
      document.getElementById('flagResult').textContent = '';
      const res = await fetch(`/api/labs/${cid}/brief`);
      const data = await res.json();
      const lab = data.lab;
      document.getElementById('modalTitle').textContent = `Hari ${String(lab.day).padStart(2,'0')} — ${lab.title}`;
      document.getElementById('modalMeta').textContent = `ID: ${lab.id} • Workspace: ${lab.workspace}`;
      document.getElementById('modalBrief').textContent = data.brief;

      const filesBox = document.getElementById('modalFiles');
      filesBox.innerHTML = '';
      if (lab.files && lab.files.length) {
        lab.files.forEach(f => {
          const a = document.createElement('a');
          a.className = 'btn-link btn-ghost';
          a.href = `/api/labs/${cid}/files/${encodeURIComponent(f)}`;
          a.textContent = `📄 ${f}`;
          filesBox.appendChild(a);
        });
      } else {
        filesBox.innerHTML = '<span class="meta">Klik Start terlebih dahulu untuk menyiapkan file lab.</span>';
      }
      document.getElementById('modal').showModal();
    }

    async function verifyFlag() {
      if (!activeModalCid) return;
      const flag = document.getElementById('flagInput').value;
      const res = await fetch(`/api/labs/${activeModalCid}/verify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ flag })
      });
      const data = await res.json();
      const el = document.getElementById('flagResult');
      el.textContent = data.correct ? '✅ Flag BENAR!' : '❌ Flag salah, coba lagi.';
      el.style.color = data.correct ? '#4ade80' : '#f87171';
    }

    function render() {
      const q = document.getElementById('search').value.trim().toLowerCase();
      const rt = document.getElementById('filterRuntime').value;
      const filtered = allLabs.filter(l => {
        if (rt !== 'all' && l.runtime_type !== rt) return false;
        if (!q) return true;
        return l.id.toLowerCase().includes(q)
          || l.title.toLowerCase().includes(q)
          || l.domain.toLowerCase().includes(q);
      });

      const runningCount = allLabs.filter(l => l.running).length;
      const serviceRunning = allLabs.filter(l => l.state === 'running').length;
      document.getElementById('stats').innerHTML = `
        <div class="stat-pill"><strong>${allLabs.length}</strong> Total Lab</div>
        <div class="stat-pill"><strong>${serviceRunning}</strong> Service Aktif</div>
        <div class="stat-pill"><strong>${runningCount}</strong> Lab Siap / Berjalan</div>
      `;

      const grid = document.getElementById('grid');
      grid.innerHTML = filtered.map(lab => {
        const badgeClass = lab.state === 'running' ? 'badge-running' : (lab.state === 'ready' ? 'badge-ready' : 'badge-stopped');
        const routeHtml = lab.target_url
          ? `<div class="route-box">Route: <strong>${lab.target_url}</strong></div>`
          : (lab.state === 'ready'
              ? `<div class="route-box">Workspace siap (${lab.files.length} file)</div>`
              : '');
        const openBtn = (lab.target_url && lab.exposure === 'http')
          ? `<a class="btn-link btn-open" href="${lab.target_url}" target="_blank" rel="noopener">Buka Lab ↗</a>`
          : '';
        return `
          <article class="card ${lab.running ? 'is-running' : ''}">
            <div class="card-top">
              <span class="day-tag">Hari ${String(lab.day).padStart(2, '0')} • ${lab.runtime_type}</span>
              <span class="badge ${badgeClass}">${lab.state}</span>
            </div>
            <h2>${lab.title}</h2>
            <div class="meta">${lab.domain} • ${lab.difficulty} • ${lab.points} pts</div>
            ${routeHtml}
            <div class="card-actions">
              <button class="btn-start" onclick="startLab('${lab.id}')" ${lab.running ? 'disabled' : ''}>▶ Start</button>
              <button class="btn-stop" onclick="stopLab('${lab.id}')" ${!lab.running ? 'disabled' : ''}>■ Stop</button>
              ${openBtn}
              <button class="btn-ghost" onclick="openDetail('${lab.id}')">Brief & File</button>
            </div>
          </article>
        `;
      }).join('');
    }

    document.getElementById('search').addEventListener('input', render);
    document.getElementById('filterRuntime').addEventListener('change', render);
    fetchLabs();
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def dashboard_home():
    return HTMLResponse(DASHBOARD_HTML)


def _pick_dashboard_port() -> int:
    raw = os.environ.get("LKS_PORT")
    if raw and raw.isdigit():
        return int(raw)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        if sock.connect_ex(("127.0.0.1", 8000)) != 0:
            return 8000
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _open_browser_when_ready(url: str) -> None:
    for _ in range(40):
        time.sleep(0.15)
        try:
            with urllib.request.urlopen(url, timeout=0.5):
                webbrowser.open(url)
                return
        except Exception:
            continue


def main() -> None:
    config.ensure_data_dirs()
    registry.load_registry(force=True)
    port = _pick_dashboard_port()
    url = f"http://127.0.0.1:{port}"
    print(f"Dapur LKS Dashboard berjalan di {url}")
    print("Tekan Ctrl+C untuk berhenti dan mematikan semua lab.")
    threading.Thread(target=_open_browser_when_ready, args=(url,), daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    main()
