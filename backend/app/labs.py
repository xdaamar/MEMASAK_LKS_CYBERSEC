"""Manajer runtime lab: artefak, layanan loopback, binary TCP, guided simulator.

Aturan keamanan:
- semua layanan bind 127.0.0.1 pada port dinamis;
- child process memiliki process group sendiri (start_new_session);
- stop hanya mematikan PID/PGID yang terverifikasi milik layanan lab ini
  (cmdline cocok + start-time /proc cocok), tidak pernah berdasarkan port;
- file publik tidak pernah keluar dari direktori public challenge.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from . import config, registry, store

_PUBLIC_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


class LabError(RuntimeError):
    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.status_code = status_code


class LabManager:
    def __init__(self) -> None:
        self._lock = threading.RLock()

    # ---------- paths ----------
    def build_dir(self, cid: str) -> Path:
        return config.get_data_dir() / "build" / cid

    def build_public_dir(self, cid: str) -> Path:
        return self.build_dir(cid) / "public"

    def build_private_dir(self, cid: str) -> Path:
        return self.build_dir(cid) / "private"

    def workspace_dir(self, cid: str) -> Path:
        return config.get_data_dir() / "workspaces" / cid

    def public_dir(self, cid: str) -> Path:
        return self.workspace_dir(cid) / "public"

    def private_dir(self, cid: str) -> Path:
        return self.workspace_dir(cid) / "private"

    def pidfile(self, cid: str) -> Path:
        return self.private_dir(cid) / "lab.pid"

    def logfile(self, cid: str) -> Path:
        return self.private_dir(cid) / "lab.log"

    # ---------- proc helpers ----------
    @staticmethod
    def _start_ticks(pid: int) -> int | None:
        try:
            raw = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
            tail = raw[raw.rfind(")") + 2 :].split()
            return int(tail[19])
        except Exception:
            return None

    @staticmethod
    def _cmdline(pid: int) -> list[str]:
        try:
            raw = Path(f"/proc/{pid}/cmdline").read_bytes()
            return [part.decode("utf-8", "replace") for part in raw.split(b"\0") if part]
        except Exception:
            return []

    def _service_abs_path(self, cid: str, service_rel: str | None) -> str:
        if not service_rel:
            return ""
        return str((config.SERVICES_DIR / service_rel).resolve())

    def _pid_matches(self, record: dict[str, Any], cid: str, service_rel: str | None) -> bool:
        try:
            pid = int(record["pid"])
            pgid = int(record["pgid"])
            ticks = int(record["start_ticks"])
            service_path = self._service_abs_path(cid, service_rel)
            if self._start_ticks(pid) != ticks:
                return False
            cmd = self._cmdline(pid)
            if not cmd or service_path not in cmd:
                return False
            return os.getpgid(pid) == pgid
        except Exception:
            return False

    def _read_pidfile(self, cid: str) -> dict[str, Any] | None:
        path = self.pidfile(cid)
        if not path.is_file():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return None

    @staticmethod
    def _reap(pid: int) -> None:
        """Reap child if it is our direct child, agar tidak menjadi zombie."""
        try:
            os.waitpid(pid, os.WNOHANG)
        except (ChildProcessError, OSError):
            pass

    def _kill_verified(self, cid: str, record: dict[str, Any], service_rel: str | None, timeout: float = 5.0) -> bool:
        if not self._pid_matches(record, cid, service_rel):
            return False
        pid = int(record["pid"])
        pgid = int(record["pgid"])
        try:
            os.killpg(pgid, signal.SIGTERM)
        except ProcessLookupError:
            self._reap(pid)
            return True
        deadline = time.time() + timeout
        while time.time() < deadline:
            self._reap(pid)
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
            except PermissionError:
                return False
            time.sleep(0.05)
        if self._pid_matches(record, cid, service_rel):
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        kill_deadline = time.time() + 2.0
        while time.time() < kill_deadline:
            self._reap(pid)
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return True
            except PermissionError:
                return False
            time.sleep(0.05)
        return True

    # ---------- build/workspace ----------
    def _ensure_build(self, cid: str) -> None:
        if not self.build_public_dir(cid).is_dir():
            from labs import builder  # import lokal untuk menghindari siklus

            builder.ensure_challenge_built(cid)
        if not self.build_public_dir(cid).is_dir():
            raise LabError(f"Build artefak challenge {cid} tidak ditemukan.", 500)

    def _copy_public(self, cid: str) -> None:
        src = self.build_public_dir(cid)
        dst = self.public_dir(cid)
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)

    def _prepare_workspace(self, cid: str, fresh: bool = False) -> None:
        ws = self.workspace_dir(cid)
        private = self.private_dir(cid)
        if fresh:
            if ws.exists():
                shutil.rmtree(ws)
        ws.mkdir(parents=True, exist_ok=True)
        private.mkdir(parents=True, exist_ok=True)
        if not self.public_dir(cid).is_dir():
            self._copy_public(cid)
        # Salin seed private (binary) bila ada dan belum ada.
        bprivate = self.build_private_dir(cid)
        if bprivate.is_dir():
            for item in bprivate.iterdir():
                target = private / item.name
                if not target.exists():
                    if item.is_dir():
                        shutil.copytree(item, target)
                    else:
                        shutil.copy2(item, target)

    def _free_port(self) -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("127.0.0.1", 0))
            return int(sock.getsockname()[1])

    # ---------- health ----------
    def _health_check(self, port: int, health: dict[str, Any] | None) -> bool:
        health = health or {"type": "http", "path": "/healthz"}
        if health.get("type") == "tcp":
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.6):
                    return True
            except OSError:
                return False
        url = f"http://127.0.0.1:{port}{health.get('path', '/healthz')}"
        try:
            with urllib.request.urlopen(url, timeout=0.7) as resp:  # noqa: S310 - loopback only
                return 200 <= resp.status < 300
        except (urllib.error.URLError, OSError, ValueError):
            return False

    # ---------- service start ----------
    def _service_env(self, cid: str, challenge: dict[str, Any], port: int) -> dict[str, str]:
        runtime = challenge["runtime"]
        flag = ""
        if runtime["type"] in ("service", "binary"):
            from . import flags as flags_mod

            flag = flags_mod.derive_flag(cid, config.get_flag_secret())
        env = {
            "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
            "HOME": str(self.private_dir(cid)),
            "LANG": "C.UTF-8",
            "PYTHONUNBUFFERED": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "LAB_HOST": "127.0.0.1",
            "LAB_PORT": str(port),
            "LAB_FLAG": flag,
            "LAB_CHALLENGE_ID": cid,
            "LAB_DATA_DIR": str(self.private_dir(cid)),
            "LAB_PUBLIC_DIR": str(self.public_dir(cid)),
            "LAB_WORKSPACE_DIR": str(self.workspace_dir(cid)),
            "LAB_REPO_ROOT": str(config.ROOT_DIR),
            "LAB_PYTHON": sys.executable,
        }
        node = config.get_node_path()
        if node:
            env["LAB_NODE_BIN"] = node
        chromium = config.get_chromium_path()
        if chromium:
            env["LAB_CHROMIUM_PATH"] = chromium
        if runtime.get("binary_name"):
            env["LAB_BINARY_NAME"] = runtime["binary_name"]
        return env

    def _start_service(self, cid: str, challenge: dict[str, Any]) -> dict[str, Any]:
        runtime = challenge["runtime"]
        service_rel = runtime.get("service")
        if not service_rel:
            raise LabError(f"Service tidak dikonfigurasi untuk {cid}", 500)
        service_path = (config.SERVICES_DIR / service_rel).resolve()
        if not service_path.is_file() or config.SERVICES_DIR.resolve() not in service_path.parents:
            raise LabError(f"Modul service tidak ditemukan: {service_rel}", 500)

        private = self.private_dir(cid)
        port = self._free_port()
        env = self._service_env(cid, challenge, port)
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
                start_new_session=True,
                close_fds=True,
            )
        finally:
            log_handle.close()
        ticks = self._start_ticks(proc.pid)
        record = {
            "pid": proc.pid,
            "pgid": proc.pid,
            "start_ticks": ticks,
            "service": service_rel,
            "port": port,
            "started_at": time.time(),
        }
        tmp = self.pidfile(cid).with_suffix(".pid.tmp")
        tmp.write_text(json.dumps(record), encoding="utf-8")
        os.replace(tmp, self.pidfile(cid))

        healthy = False
        deadline = time.time() + 12.0
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            if self._health_check(port, runtime.get("health")):
                healthy = True
                break
            time.sleep(0.12)
        if not healthy:
            self._kill_verified(cid, record, service_rel)
            try:
                self.pidfile(cid).unlink(missing_ok=True)
            except OSError:
                pass
            tail = ""
            try:
                tail = log_path.read_text(encoding="utf-8", errors="replace")[-800:]
            except OSError:
                pass
            raise LabError(f"Layanan lab {cid} gagal sehat: {tail.strip()}", 500)
        return self._status_running(cid, challenge, record)

    def _status_running(self, cid: str, challenge: dict[str, Any], record: dict[str, Any]) -> dict[str, Any]:
        runtime = challenge["runtime"]
        port = int(record["port"])
        exposure = runtime["exposure"]
        target_url = None
        if exposure == "http":
            target_url = f"http://127.0.0.1:{port}"
        elif exposure == "tcp":
            target_url = f"tcp://127.0.0.1:{port}"
        return {
            "challenge_id": cid,
            "runtime_type": runtime["type"],
            "state": "running",
            "running": True,
            "prepared": True,
            "healthy": True,
            "host": "127.0.0.1",
            "port": port,
            "target_url": target_url,
            "exposure": exposure,
            "files": self.list_files(cid),
        }

    # ---------- public API ----------
    def start(self, cid: str, challenge: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            challenge = challenge or registry.get_challenge(cid)
            self._ensure_build(cid)
            runtime = challenge["runtime"]
            if runtime["type"] in ("service", "binary"):
                record = self._read_pidfile(cid)
                if record and self._pid_matches(record, cid, runtime.get("service")):
                    return self._status_running(cid, challenge, record)
                # Bersihkan pidfile stale tanpa membunuh proses asing.
                self.pidfile(cid).unlink(missing_ok=True)
                self._prepare_workspace(cid, fresh=False)
                return self._start_service(cid, challenge)
            self._prepare_workspace(cid, fresh=False)
            files = self.list_files(cid)
            return {
                "challenge_id": cid,
                "runtime_type": runtime["type"],
                "state": "ready" if runtime["type"] != "guided" else "ready",
                "running": False,
                "prepared": True,
                "healthy": True,
                "host": "127.0.0.1",
                "port": None,
                "target_url": None,
                "exposure": runtime["exposure"],
                "files": files,
            }

    def stop(self, cid: str, challenge: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            challenge = challenge or registry.get_challenge(cid)
            runtime = challenge["runtime"]
            if runtime["type"] in ("service", "binary"):
                record = self._read_pidfile(cid)
                if record:
                    matched = self._pid_matches(record, cid, runtime.get("service"))
                    if matched:
                        self._kill_verified(cid, record, runtime.get("service"))
                    self.pidfile(cid).unlink(missing_ok=True)
            return {
                "challenge_id": cid,
                "runtime_type": runtime["type"],
                "state": "stopped",
                "running": False,
                "prepared": self.public_dir(cid).is_dir(),
                "healthy": None,
                "host": "127.0.0.1",
                "port": None,
                "target_url": None,
                "exposure": runtime["exposure"],
                "files": self.list_files(cid),
            }

    def reset(self, cid: str, challenge: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            challenge = challenge or registry.get_challenge(cid)
            self.stop(cid, challenge)
            ws = self.workspace_dir(cid)
            if ws.exists():
                shutil.rmtree(ws)
            return self.start(cid, challenge)

    def status(self, cid: str, challenge: dict[str, Any] | None = None) -> dict[str, Any]:
        with self._lock:
            challenge = challenge or registry.get_challenge(cid)
            runtime = challenge["runtime"]
            prepared = self.public_dir(cid).is_dir()
            if runtime["type"] in ("service", "binary"):
                record = self._read_pidfile(cid)
                if record and self._pid_matches(record, cid, runtime.get("service")):
                    return self._status_running(cid, challenge, record)
                return {
                    "challenge_id": cid,
                    "runtime_type": runtime["type"],
                    "state": "stopped",
                    "running": False,
                    "prepared": prepared,
                    "healthy": False if prepared else None,
                    "host": "127.0.0.1",
                    "port": None,
                    "target_url": None,
                    "exposure": runtime["exposure"],
                    "files": self.list_files(cid),
                }
            return {
                "challenge_id": cid,
                "runtime_type": runtime["type"],
                "state": "ready" if prepared else "stopped",
                "running": False,
                "prepared": prepared,
                "healthy": True if prepared else None,
                "host": "127.0.0.1",
                "port": None,
                "target_url": None,
                "exposure": runtime["exposure"],
                "files": self.list_files(cid),
            }

    def list_files(self, cid: str) -> list[dict[str, Any]]:
        pdir = self.public_dir(cid)
        if not pdir.is_dir():
            return []
        files = []
        for entry in sorted(pdir.iterdir(), key=lambda p: p.name):
            if entry.is_symlink() or not entry.is_file():
                continue
            files.append(
                {
                    "name": entry.name,
                    "size": entry.stat().st_size,
                    "download_url": f"/api/challenges/{cid}/files/{entry.name}",
                }
            )
        return files

    def resolve_public_file(self, cid: str, filename: str) -> Path:
        if not _PUBLIC_NAME_RE.match(filename) or ".." in filename:
            raise LabError("Nama file tidak valid.", 400)
        pdir = self.public_dir(cid).resolve()
        if not pdir.is_dir():
            raise LabError("Lab belum dijalankan.", 404)
        candidate = pdir / filename
        if candidate.is_symlink():
            raise LabError("File tidak valid.", 400)
        resolved = candidate.resolve()
        if resolved.parent != pdir or not resolved.is_file():
            raise LabError("File tidak ditemukan.", 404)
        return resolved

    # ---------- orphan cleanup ----------
    def cleanup_orphans(self) -> None:
        data = config.get_data_dir()
        ws_root = data / "workspaces"
        if not ws_root.is_dir():
            return
        reg: dict[str, dict[str, Any]] = {}
        try:
            reg = registry.load_registry()
        except Exception:
            reg = {}
        for ws in ws_root.iterdir():
            if not ws.is_dir():
                continue
            cid = ws.name
            pidfile = ws / "private" / "lab.pid"
            if not pidfile.is_file():
                continue
            try:
                record = json.loads(pidfile.read_text(encoding="utf-8"))
            except Exception:
                pidfile.unlink(missing_ok=True)
                continue
            challenge = reg.get(cid)
            service_rel = record.get("service") if record else None
            if challenge:
                service_rel = challenge["runtime"].get("service")
                # Pastikan hanya process milik repo ini yang dihentikan.
                if record.get("service") != service_rel:
                    service_rel = record.get("service")
            if service_rel and self._pid_matches(record, cid, service_rel):
                self._kill_verified(cid, record, service_rel)
            pidfile.unlink(missing_ok=True)

    def stop_all(self) -> None:
        data = config.get_data_dir()
        ws_root = data / "workspaces"
        if not ws_root.is_dir():
            return
        try:
            reg = registry.load_registry()
        except Exception:
            reg = {}
        for cid, challenge in reg.items():
            self.stop(cid, challenge)


manager = LabManager()
