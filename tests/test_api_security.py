"""Test keamanan: tidak ada kebocoran flag/walkthrough/hint, gating server-side, privasi log."""

from __future__ import annotations

import json
import os
import re
import sqlite3
import stat
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FLAG_RE = re.compile(r"LKS\{[0-9a-f]{24}\}")

ARTIFACT_ID = "01-linux-ssh-sudo-audit"
SERVICE_ID = "05-web-idor-invoice"
OTHER_ID = "11-crypto-vigenere-crib"


def _public_payload_dump(client) -> str:
    parts = []
    for path in ("/api/health", "/api/meta", "/api/challenges", "/api/dashboard", "/api/plan", "/api/skills", "/api/review", "/api/resources"):
        r = client.get(path)
        assert r.status_code == 200, (path, r.text)
        parts.append(r.text)
    listing = client.get("/api/challenges").json()
    for item in listing["items"]:
        cid = item["id"]
        for path in (f"/api/challenges/{cid}", f"/api/challenges/{cid}/attempts", f"/api/challenges/{cid}/notes"):
            r = client.get(path)
            assert r.status_code == 200, (path, r.text)
            parts.append(r.text)
    return "\n".join(parts)


def test_public_api_never_leaks_flags_digests_or_secret(client, flag_secret, expected_flag):
    from backend.app import config, registry

    dump = _public_payload_dump(client)
    assert not FLAG_RE.search(dump), "Flag berformat LKS{24 hex} bocor di API publik"
    for ch in registry.ordered_challenges():
        assert expected_flag(ch["id"]) not in dump
    vault = json.loads((config.get_data_dir() / "flags.json").read_text(encoding="utf-8"))
    for digest in vault["challenges"].values():
        assert digest not in dump
    assert flag_secret not in dump
    assert "walkthrough_md" not in dump
    for folder in sorted((ROOT / "challenges").iterdir()):
        if folder.is_dir():
            wt = (folder / "WALKTHROUGH.md").read_text(encoding="utf-8").strip()
            first_lines = " ".join(line.strip() for line in wt.splitlines()[:6] if line.strip())
            assert first_lines[:120] not in dump, f"Walkthrough {folder.name} bocor"


def test_locked_hints_bodies_not_exposed_until_unlocked(client):
    from backend.app import registry

    for ch in registry.ordered_challenges():
        r = client.get(f"/api/challenges/{ch['id']}")
        assert r.status_code == 200
        data = r.json()
        assert data["hints"] == []
        assert data["next_hint"] == {"level": 1, "cost": ch["hints"][0]["cost"]}
        text = r.text
        for hint in ch["hints"]:
            assert hint["body"] not in text, f"Hint {hint['level']} {ch['id']} bocor sebelum unlock"
        assert data["debrief_md"] is None
        assert data["mitigations"] == []
        assert data["reflection_questions"] == []
        assert data["debrief_unlocked"] is False
        assert data["progress"]["debrief_unlocked"] is False


def test_hint_unlock_is_progressive_and_server_side(client):
    cid = SERVICE_ID
    r = client.post(f"/api/challenges/{cid}/hints/2/unlock")
    assert r.status_code == 409
    r = client.post(f"/api/challenges/{cid}/hints/99/unlock")
    assert r.status_code == 404

    r = client.post(f"/api/challenges/{cid}/hints/1/unlock")
    assert r.status_code == 200
    h1 = r.json()
    assert h1["level"] == 1 and h1["already_unlocked"] is False
    assert h1["body"]
    detail = client.get(f"/api/challenges/{cid}").json()
    assert [h["level"] for h in detail["hints"]] == [1]
    assert detail["next_hint"]["level"] == 2
    # Hint 2 belum boleh bocor.
    from backend.app import registry

    ch = registry.get_challenge(cid)
    text = client.get(f"/api/challenges/{cid}").text
    for hint in ch["hints"][1:]:
        assert hint["body"] not in text
    # Idempotent: unlock ulang tidak menambah biaya.
    again = client.post(f"/api/challenges/{cid}/hints/1/unlock").json()
    assert again["already_unlocked"] is True
    assert again["progress"]["hints_unlocked"] == 1
    assert again["progress"]["hints_cost"] == ch["hints"][0]["cost"]


def test_walkthrough_requires_explicit_surrender_even_after_solve(client, expected_flag):
    cid = ARTIFACT_ID
    r = client.get(f"/api/challenges/{cid}/walkthrough")
    assert r.status_code == 403
    assert "terkunci" in r.json()["detail"].lower()

    # Body kosong / confirm false harus ditolak.
    for body in ({}, {"confirm": False}, {"confirm": "false"}):
        r = client.post(f"/api/challenges/{cid}/surrender", json=body)
        assert r.status_code in (400, 422)
    assert client.get(f"/api/challenges/{cid}").json()["progress"]["walkthrough_unlocked"] is False

    # Bahkan setelah solve, walkthrough tetap terkunci sampai surrender eksplisit.
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    assert r.json()["correct"] is True
    assert client.get(f"/api/challenges/{cid}/walkthrough").status_code == 403
    assert client.get(f"/api/challenges/{cid}").json()["progress"]["walkthrough_unlocked"] is False

    r = client.post(f"/api/challenges/{cid}/surrender", json={"confirm": True})
    assert r.status_code == 200
    body = r.json()
    assert body["walkthrough_md"]
    assert body["progress"]["walkthrough_unlocked"] is True
    assert body["progress"]["status"] == "solved"
    assert body["progress"]["score"] == 100  # skor yang sudah diperoleh tidak dihapus
    r = client.get(f"/api/challenges/{cid}/walkthrough")
    assert r.status_code == 200
    assert r.json()["walkthrough_md"] == body["walkthrough_md"]


def test_debrief_and_reflection_locked_until_solved_or_surrendered(client):
    cid = ARTIFACT_ID
    r = client.post(f"/api/challenges/{cid}/reflection", json={"answers": ["jawaban"], "needs_review": False})
    assert r.status_code == 403
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["debrief_unlocked"] is False
    assert detail["debrief_md"] is None
    assert detail["mitigations"] == []
    assert detail["reflection_questions"] == []

    r = client.post(f"/api/challenges/{cid}/surrender", json={"confirm": True})
    assert r.status_code == 200
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["debrief_unlocked"] is True
    assert detail["debrief_md"]
    assert detail["mitigations"]
    assert len(detail["reflection_questions"]) >= 2
    r = client.post(f"/api/challenges/{cid}/reflection", json={"answers": ["Refleksi pertama"], "needs_review": False})
    assert r.status_code == 200, r.text
    assert r.json()["reflection"]["completed_at"] is not None
    assert r.json()["progress"]["reflection_completed"] is True


def test_attempt_log_never_stores_plaintext_flag_and_api_hides_it(client, expected_flag, data_dir):
    cid = SERVICE_ID
    marker = "LKS{marker_salah_tidak_boleh_tersimpan_0123456789}"
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": marker})
    assert r.status_code == 200 and r.json()["correct"] is False
    good = expected_flag(cid)
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": good})
    assert r.status_code == 200 and r.json()["correct"] is True

    raw = client.get(f"/api/challenges/{cid}/attempts").text
    assert marker not in raw
    assert good not in raw
    assert expected_flag(SERVICE_ID) not in raw
    attempts = client.get(f"/api/challenges/{cid}/attempts").json()["attempts"]
    assert len(attempts) == 2
    assert set(attempts[0]) == {"id", "submitted_at", "correct"}
    assert attempts[0]["correct"] is True and attempts[1]["correct"] is False

    # Periksa langsung database: tidak ada plaintext flag di attempt_log/progress.
    db_path = data_dir / "app.db"
    con = sqlite3.connect(db_path)
    try:
        dump = "\n".join(str(row) for table in ("attempt_log", "progress", "hint_unlocks", "reflections") for row in con.execute(f"SELECT * FROM {table}"))
    finally:
        con.close()
    assert marker not in dump
    assert good not in dump


def test_vault_and_secret_files_are_hashed_and_private(client, data_dir, expected_flag):
    from backend.app import config

    vault_path = data_dir / "flags.json"
    secret_path = data_dir / "flag_secret.key"
    vault_text = vault_path.read_text(encoding="utf-8")
    vault = json.loads(vault_text)
    assert vault["algorithm"] == "HMAC-SHA256"
    assert len(vault["challenges"]) == 30
    assert not FLAG_RE.search(vault_text)
    assert expected_flag(SERVICE_ID) not in vault_text
    for cid, digest in vault["challenges"].items():
        assert re.fullmatch(r"[0-9a-f]{64}", digest)
        assert digest != expected_flag(cid)
    # Secret dari env test tidak ditulis ke flag_secret.key; jika ada file harus 0600.
    if secret_path.exists():
        assert stat.S_IMODE(secret_path.stat().st_mode) == 0o600
    assert stat.S_IMODE(vault_path.stat().st_mode) == 0o600


def test_frontend_bundle_contains_no_flags_walkthroughs_or_secrets(flag_secret):
    dist = ROOT / "frontend" / "dist"
    assert (dist / "index.html").is_file(), "Frontend belum dibangun (npm run build)"
    blobs = []
    for path in dist.rglob("*"):
        if path.is_file() and path.suffix in (".html", ".js", ".css", ".json", ".map", ".txt"):
            blobs.append(path.read_text(encoding="utf-8", errors="ignore"))
    bundle = "\n".join(blobs)
    assert not FLAG_RE.search(bundle)
    assert flag_secret not in bundle
    # Pastikan tidak ada isi walkthrough nyata yang ikut ter-bundle.
    for folder in sorted((ROOT / "challenges").iterdir()):
        if folder.is_dir():
            marker = (folder / "WALKTHROUGH.md").read_text(encoding="utf-8").splitlines()[0].strip()
            if len(marker) > 12:
                assert marker not in bundle, f"Judul walkthrough {folder.name} bocor di bundle"


def test_security_headers_present(client):
    r = client.get("/api/health")
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["Referrer-Policy"] == "no-referrer"
    assert "access-control-allow-origin" not in {k.lower() for k in r.headers}


def test_unknown_api_route_is_404_json_not_spa(client):
    r = client.get("/api/tidak-ada")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/json")


def test_file_download_rejects_traversal_and_symlink(client, data_dir):
    cid = ARTIFACT_ID
    client.post(f"/api/challenges/{cid}/lab/start")
    files = client.get(f"/api/challenges/{cid}/files").json()["files"]
    assert files, "Berkas lab harus terdaftar setelah start"
    ok = client.get(files[0]["download_url"])
    assert ok.status_code == 200

    for bad in ("..%2F..%2Fflags.json", "..%2Fprivate%2Fsecret", "%2e%2e", ".hidden", "sub%2Ffile.txt"):
        r = client.get(f"/api/challenges/{cid}/files/{bad}")
        assert r.status_code in (400, 404), (bad, r.status_code)
        assert "HMAC-SHA256" not in r.text

    # Symlink yang mengarah ke vault/secret harus ditolak dan tidak didaftarkan.
    public = data_dir / "workspaces" / cid / "public"
    link = public / "link_rahasia.txt"
    link.symlink_to(data_dir / "flags.json")
    listed = [f["name"] for f in client.get(f"/api/challenges/{cid}/files").json()["files"]]
    assert "link_rahasia.txt" not in listed
    r = client.get(f"/api/challenges/{cid}/files/link_rahasia.txt")
    assert r.status_code in (400, 404)
    assert "HMAC-SHA256" not in r.text
    client.post(f"/api/challenges/{cid}/lab/reset", json={"confirm": True})
    client.post(f"/api/challenges/{cid}/lab/stop")


def test_api_rejects_malformed_inputs(client, expected_flag):
    cid = ARTIFACT_ID
    assert client.post(f"/api/challenges/{cid}/submit", json={}).status_code == 422
    assert client.post(f"/api/challenges/{cid}/submit", json={"flag": ""}).status_code == 422
    assert client.post(f"/api/challenges/{cid}/submit", json={"flag": "x" * 300}).status_code == 422
    assert client.get("/api/challenges/tidak-ada").status_code == 404
    assert client.post("/api/challenges/tidak-ada/lab/start").status_code == 404
    # Mengirim flag dengan spasi di ujung tetap diterima setelah trim.
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": "  " + expected_flag(cid) + "\n"})
    assert r.status_code == 200 and r.json()["correct"] is True


def test_reset_lab_requires_confirm_and_preserves_learning_progress(client, expected_flag, data_dir):
    cid = ARTIFACT_ID
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": expected_flag(cid)})
    assert r.json()["correct"] is True
    client.post(f"/api/challenges/{cid}/hints/1/unlock")
    client.post(f"/api/challenges/{cid}/surrender", json={"confirm": True})
    client.post(f"/api/challenges/{cid}/reflection", json={"answers": ["Simpan refleksi ini"], "needs_review": False})
    client.put(f"/api/challenges/{cid}/notes", json={"content": "Catatan penting"})
    client.post(f"/api/challenges/{cid}/lab/start")
    (data_dir / "workspaces" / cid / "public" / "coretan.txt").write_text("ubah", encoding="utf-8")

    for body in ({}, {"confirm": False}):
        r = client.post(f"/api/challenges/{cid}/lab/reset", json=body)
        assert r.status_code == 400
    assert (data_dir / "workspaces" / cid / "public" / "coretan.txt").exists()

    r = client.post(f"/api/challenges/{cid}/lab/reset", json={"confirm": True})
    assert r.status_code == 200
    assert not (data_dir / "workspaces" / cid / "public" / "coretan.txt").exists()
    detail = client.get(f"/api/challenges/{cid}").json()
    assert detail["progress"]["status"] == "solved"
    assert detail["progress"]["score"] == 100
    assert detail["progress"]["hints_unlocked"] == 1
    assert detail["progress"]["walkthrough_unlocked"] is True
    assert detail["progress"]["reflection_completed"] is True
    assert detail["note"] == "Catatan penting"
    client.post(f"/api/challenges/{cid}/lab/stop")
