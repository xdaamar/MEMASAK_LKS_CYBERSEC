"""Lab 09 — Buku tamu dengan celah stored XSS dan admin bot lokal."""

from __future__ import annotations

import html
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import data_dir, get_flag, lab_app, run_lab_app  # noqa: E402

from flask import jsonify, make_response, request  # noqa: E402

app = lab_app("web_xss")
DB_PATH = data_dir() / "guestbook.db"
FLAG = get_flag()
REPO_ROOT = Path(os.environ.get("LAB_REPO_ROOT", str(Path(__file__).resolve().parents[2])))
BOT_SCRIPT = REPO_ROOT / "services" / "web_xss" / "bot.mjs"


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS guestbook (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()
    conn.close()


INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Buku Tamu Sekolah</title>
<style>body{font-family:sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem}
input,textarea{width:100%;padding:.5rem;margin:.25rem 0 1rem}button{padding:.5rem 1rem}</style>
</head><body>
<h1>Buku Tamu Sekolah</h1>
<p>Kirim pesan: <code>POST /api/guestbook</code> (JSON: author, content).
Admin akan meninjau pesan lewat tombol laporan: <code>POST /api/report</code>.</p>
<form id="f"><input id="author" placeholder="Nama" value="tamu"><textarea id="content" placeholder="Pesan"></textarea>
<button type="submit">Kirim</button></form>
<pre id="out"></pre>
<script>
document.getElementById('f').addEventListener('submit', async (e) => {
  e.preventDefault();
  const r = await fetch('/api/guestbook', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({author: document.getElementById('author').value, content: document.getElementById('content').value})});
  document.getElementById('out').textContent = await r.text();
});
</script></body></html>"""


@app.get("/")
def index():
    return INDEX_HTML


@app.post("/api/guestbook")
def add_entry():
    payload = request.get_json(silent=True) or request.form
    author = str(payload.get("author") or "anonim")[:80]
    content = str(payload.get("content") or "")
    if not content.strip():
        return jsonify({"error": "Pesan kosong"}), 400
    if len(content) > 2000:
        return jsonify({"error": "Pesan terlalu panjang"}), 400
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.execute(
        "INSERT INTO guestbook (author, content) VALUES (?, ?)", (author, content)
    )
    conn.commit()
    entry_id = cur.lastrowid
    conn.close()
    return jsonify({"stored": True, "id": entry_id})


@app.get("/api/guestbook")
def list_entries():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, author, content, created_at FROM guestbook ORDER BY id DESC LIMIT 100"
    ).fetchall()
    conn.close()
    return jsonify({"entries": [dict(r) for r in rows]})


@app.get("/admin")
def admin():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id, author, content FROM guestbook ORDER BY id DESC LIMIT 100"
    ).fetchall()
    conn.close()
    # SENGAJA RENTAN: konten tamu dirender tanpa escaping (stored XSS).
    items = "".join(
        f"<li><strong>{html.escape(r['author'])}</strong>: {r['content']}</li>" for r in rows
    )
    page = (
        "<!doctype html><html lang='id'><head><meta charset='utf-8'>"
        "<title>Panel Admin Buku Tamu</title></head><body>"
        "<h1>Panel Tinjauan Admin</h1><p>Pesan terbaru:</p>"
        f"<ul id='messages'>{items}</ul></body></html>"
    )
    resp = make_response(page)
    # Flag diletakkan sebagai cookie sesi admin yang tidak HttpOnly (skenario latihan).
    resp.set_cookie("admin_flag", FLAG, httponly=False, samesite="Lax", path="/")
    return resp


@app.post("/api/report")
def report():
    node = os.environ.get("LAB_NODE_BIN")
    chromium = os.environ.get("LAB_CHROMIUM_PATH", "")
    if not node or not Path(node).exists():
        return jsonify({"error": "Node.js untuk admin bot tidak tersedia"}), 503
    if not BOT_SCRIPT.is_file():
        return jsonify({"error": "Skrip admin bot tidak ditemukan"}), 503
    port = os.environ["LAB_PORT"]
    url = f"http://127.0.0.1:{port}/admin"
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "HOME": str(data_dir()),
        "NODE_PATH": str(REPO_ROOT / "node_modules"),
    }
    try:
        proc = subprocess.run(
            [node, str(BOT_SCRIPT), url, chromium],
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=20,
        )
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Admin bot timeout"}), 504
    if proc.returncode != 0:
        return jsonify({"error": "Admin bot gagal", "detail": (proc.stderr or "")[-400:]}), 502
    return jsonify({"visited": True, "url": url})


if __name__ == "__main__":
    init_db()
    run_lab_app(app)
