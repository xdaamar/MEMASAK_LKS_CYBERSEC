"""Test lifecycle runtime lab: artefak, layanan loopback, binary TCP, guided, PID hygiene."""

from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import requests

ARTIFACT_ID = "01-linux-ssh-sudo-audit"
SERVICE_ID = "05-web-idor-invoice"
BINARY_ID = "19-binary-stack-bof"
GUIDED_ID = "27-boot2root-linux-cron"


def _tcp_listening(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            return True
    except OSError:
        return False


def _wait_until(predicate, timeout: float = 5.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        time.sleep(0.1)
    return predicate()


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _listening_loopback_only(port: int) -> bool:
    hex_port = f"{port:04X}"
    seen = False
    for name in ("/proc/net/tcp", "/proc/net/tcp6"):
        path = Path(name)
        if not path.is_file():
            continue
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            parts = line.split()
            if len(parts) < 4:
                continue
            local, state = parts[1], parts[3]
            if state != "0A":  # LISTEN
                continue
            addr, _, p = local.partition(":")
            if p != hex_port:
                continue
            seen = True
            if name.endswith("tcp"):
                if addr != "0100007F":
                    return False
            else:
                # tcp6 loopback ::1 atau IPv4-mapped 127.0.0.1
                if addr not in ("00000000000000000000000001000000", "0000000000000000FFFF00000100007F"):
                    return False
    return seen


def test_artifact_lab_prepare_list_download_stop(client, data_dir):
    cid = ARTIFACT_ID
    status = client.get(f"/api/challenges/{cid}/lab/status").json()
    assert status["prepared"] is False and status["running"] is False
    files_before = client.get(f"/api/challenges/{cid}/files").json()["files"]
    assert files_before == []

    r = client.post(f"/api/challenges/{cid}/lab/start")
    assert r.status_code == 200
    body = r.json()
    assert body["runtime_type"] == "artifact"
    assert body["prepared"] is True and body["running"] is False
    assert body["host"] == "127.0.0.1"
    assert body["port"] is None and body["target_url"] is None
    names = [f["name"] for f in body["files"]]
    assert names == sorted(names) and len(names) >= 5
    assert (data_dir / "workspaces" / cid / "public" / "baseline.md").is_file()

    listed = client.get(f"/api/challenges/{cid}/files").json()["files"]
    assert listed == body["files"]
    r = client.get(listed[0]["download_url"])
    assert r.status_code == 200
    assert r.content == (data_dir / "workspaces" / cid / "public" / listed[0]["name"]).read_bytes()
    assert r.headers["x-content-type-options"] == "nosniff"

    # Start idempotent.
    again = client.post(f"/api/challenges/{cid}/lab/start").json()
    assert again["prepared"] is True

    stop = client.post(f"/api/challenges/{cid}/lab/stop").json()
    assert stop["running"] is False and stop["state"] == "stopped"
    assert stop["prepared"] is True  # berkas tetap ada sampai reset


def test_guided_lab_prepares_simulator_and_docs(client, data_dir):
    cid = GUIDED_ID
    r = client.post(f"/api/challenges/{cid}/lab/start")
    assert r.status_code == 200
    body = r.json()
    assert body["runtime_type"] == "guided"
    assert body["prepared"] is True
    assert body["running"] is False
    assert body["exposure"] == "none"
    names = [f["name"] for f in body["files"]]
    assert {"boot2root_sim.py", "README_GUIDED.md", "VM_GUIDE.md"} <= set(names)
    ws = data_dir / "workspaces" / cid / "public"
    assert (ws / "boot2root_sim.py").is_file()
    readme = (ws / "README_GUIDED.md").read_text(encoding="utf-8").lower()
    assert "simulasi" in readme or "simulator" in readme
    assert "bukan" in readme  # label jujur bahwa ini bukan VM nyata
    vmg = (ws / "VM_GUIDE.md").read_text(encoding="utf-8").lower()
    assert "opsional" in vmg


def test_service_lab_start_health_loopback_stop(client, data_dir):
    cid = SERVICE_ID
    r = client.post(f"/api/challenges/{cid}/lab/start")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["runtime_type"] == "service"
    assert body["running"] is True and body["healthy"] is True
    assert body["host"] == "127.0.0.1"
    port = body["port"]
    assert isinstance(port, int) and port > 0
    assert body["target_url"] == f"http://127.0.0.1:{port}"
    assert _tcp_listening(port)
    assert _listening_loopback_only(port)

    pidfile = data_dir / "workspaces" / cid / "private" / "lab.pid"
    record = json.loads(pidfile.read_text(encoding="utf-8"))
    assert set(record) >= {"pid", "pgid", "start_ticks", "port", "service"}
    assert record["port"] == port
    assert record["pid"] == record["pgid"]  # start_new_session
    assert record["service"] == "web_idor/server.py"
    pid = record["pid"]
    assert _pid_alive(pid)
    cmdline = Path(f"/proc/{pid}/cmdline").read_bytes().decode("utf-8", "replace")
    assert "web_idor/server.py" in cmdline

    # Health langsung ke target loopback.
    health = requests.get(f"http://127.0.0.1:{port}/healthz", timeout=5)
    assert health.status_code == 200 and health.json()["status"] == "ok"

    # Start ulang mengembalikan proses yang sama (tidak spawn ganda).
    again = client.post(f"/api/challenges/{cid}/lab/start").json()
    assert again["port"] == port
    assert again["target_url"] == body["target_url"]
    record2 = json.loads(pidfile.read_text(encoding="utf-8"))
    assert record2["pid"] == pid

    stop = client.post(f"/api/challenges/{cid}/lab/stop")
    assert stop.status_code == 200
    stop_body = stop.json()
    assert stop_body["running"] is False and stop_body["target_url"] is None
    assert not pidfile.exists()
    assert _wait_until(lambda: not _pid_alive(pid))
    assert _wait_until(lambda: not _tcp_listening(port))
    # Stop idempotent saat sudah berhenti.
    assert client.post(f"/api/challenges/{cid}/lab/stop").status_code == 200


def test_binary_lab_tcp_target_start_and_stop(client, data_dir):
    cid = BINARY_ID
    r = client.post(f"/api/challenges/{cid}/lab/start")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["runtime_type"] == "binary"
    assert body["running"] is True and body["exposure"] == "tcp"
    port = body["port"]
    assert body["target_url"] == f"tcp://127.0.0.1:{port}"
    assert _listening_loopback_only(port)
    pidfile = data_dir / "workspaces" / cid / "private" / "lab.pid"
    pid = json.loads(pidfile.read_text(encoding="utf-8"))["pid"]
    # Koneksi TCP diterima dan binary dijalankan per koneksi (kirim input lalu tutup).
    with socket.create_connection(("127.0.0.1", port), timeout=5) as sock:
        sock.sendall(b"halo\n")
        sock.shutdown(socket.SHUT_WR)
        data = sock.recv(4096)
    assert data  # ada banner/respons dari binary
    assert client.post(f"/api/challenges/{cid}/lab/stop").status_code == 200
    assert _wait_until(lambda: not _pid_alive(pid))
    assert _wait_until(lambda: not _tcp_listening(port))


def test_reset_restores_workspace_from_pristine_build(client, data_dir):
    cid = ARTIFACT_ID
    client.post(f"/api/challenges/{cid}/lab/start")
    public = data_dir / "workspaces" / cid / "public"
    original = (public / "baseline.md").read_bytes()
    (public / "baseline.md").write_bytes(b"RUSAK")
    (public / "file_tambahan.txt").write_text("tambahan", encoding="utf-8")

    assert client.post(f"/api/challenges/{cid}/lab/reset", json={"confirm": False}).status_code == 400
    r = client.post(f"/api/challenges/{cid}/lab/reset", json={"confirm": True})
    assert r.status_code == 200
    assert (public / "baseline.md").read_bytes() == original
    assert not (public / "file_tambahan.txt").exists()
    client.post(f"/api/challenges/{cid}/lab/stop")


def test_stop_never_kills_foreign_pid_from_stale_pidfile(client, data_dir):
    cid = SERVICE_ID
    client.post(f"/api/challenges/{cid}/lab/start")
    client.post(f"/api/challenges/{cid}/lab/stop")
    private = data_dir / "workspaces" / cid / "private"
    private.mkdir(parents=True, exist_ok=True)

    decoy = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"], start_new_session=True)
    try:
        raw = Path(f"/proc/{decoy.pid}/stat").read_text(encoding="utf-8")
        ticks = int(raw[raw.rfind(")") + 2 :].split()[19])
        stale = {
            "pid": decoy.pid,
            "pgid": os.getpgid(decoy.pid),
            "start_ticks": ticks,
            "port": 1,
            "service": "web_idor/server.py",
        }
        (private / "lab.pid").write_text(json.dumps(stale), encoding="utf-8")

        # stop tidak boleh membunuh proses asing yang cmdline-nya tidak cocok.
        r = client.post(f"/api/challenges/{cid}/lab/stop")
        assert r.status_code == 200
        time.sleep(0.3)
        assert _pid_alive(decoy.pid), "Proses asing terbunuh oleh stop lab!"

        # Start berikutnya harus mengabaikan pidfile stale lalu menjalankan layanan baru.
        (private / "lab.pid").write_text(json.dumps(stale), encoding="utf-8")
        r = client.post(f"/api/challenges/{cid}/lab/start")
        assert r.status_code == 200, r.text
        assert r.json()["running"] is True
        new_record = json.loads((private / "lab.pid").read_text(encoding="utf-8"))
        assert new_record["pid"] != decoy.pid
        assert _pid_alive(decoy.pid), "Proses asing terbunuh saat start lab!"
    finally:
        try:
            decoy.kill()
            decoy.wait(timeout=5)
        except Exception:
            pass
        client.post(f"/api/challenges/{cid}/lab/stop")


def test_lab_endpoints_404_unknown_and_require_challenge(client):
    for method, path in (
        ("post", "/api/challenges/tidak-ada/lab/start"),
        ("post", "/api/challenges/tidak-ada/lab/stop"),
        ("post", "/api/challenges/tidak-ada/lab/reset"),
        ("get", "/api/challenges/tidak-ada/lab/status"),
        ("get", "/api/challenges/tidak-ada/files"),
    ):
        kwargs = {"json": {"confirm": True}} if path.endswith("reset") else {}
        r = getattr(client, method)(path, **kwargs)
        assert r.status_code == 404, path

