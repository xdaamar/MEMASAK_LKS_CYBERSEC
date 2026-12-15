"""Lab 05 — Portal Tiket Magang dengan celah IDOR pada profil pengguna."""

from __future__ import annotations

import secrets
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import data_dir, get_flag, lab_app, run_lab_app  # noqa: E402

from flask import jsonify, make_response, request  # noqa: E402

app = lab_app("web_idor")
DB_PATH = data_dir() / "portal.db"
FLAG = get_flag()


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            invoice_note TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at INTEGER NOT NULL
        );
        """
    )
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO users (id, username, password, role, invoice_note) VALUES (?, ?, ?, ?, ?)",
            [
                (
                    1001,
                    "peserta",
                    "peserta123",
                    "peserta",
                    "Tagihan pelatihan mingguan: Rp150.000 (lunas).",
                ),
                (
                    1002,
                    "bendahara",
                    "bendahara-" + secrets.token_hex(8),
                    "bendahara",
                    "Catatan audit internal (rahasia): " + FLAG,
                ),
            ],
        )
        conn.commit()
    conn.close()


INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Portal Tiket Magang</title></head><body>
<h1>Portal Tiket Magang</h1>
<p>API: <code>POST /api/login</code> (username, password),
<code>GET /api/me</code>, <code>GET /api/profile/&lt;id&gt;</code>.</p>
<p>Akun demo: <code>peserta</code> / <code>peserta123</code>.</p>
</body></html>"""


def current_user():
    token = request.cookies.get("sid")
    if not token:
        return None
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT u.id, u.username, u.role, u.invoice_note FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ?",
        (token,),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


@app.get("/")
def index():
    return INDEX_HTML


@app.post("/api/login")
def login():
    payload = request.get_json(silent=True) or request.form
    username = (payload.get("username") or "").strip()
    password = (payload.get("password") or "").strip()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT id, username, role, invoice_note FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    if not row:
        conn.close()
        return jsonify({"error": "Kredensial salah"}), 401
    token = secrets.token_hex(16)
    conn.execute(
        "INSERT INTO sessions (token, user_id, created_at) VALUES (?, ?, strftime('%s','now'))",
        (token, row["id"]),
    )
    conn.commit()
    conn.close()
    resp = make_response(
        jsonify(
            {
                "authenticated": True,
                "user": {
                    "id": row["id"],
                    "username": row["username"],
                    "role": row["role"],
                },
            }
        )
    )
    resp.set_cookie("sid", token, httponly=True, samesite="Lax", path="/")
    return resp


@app.get("/api/me")
def me():
    user = current_user()
    if not user:
        return jsonify({"error": "Belum login"}), 401
    return jsonify({"user": user})


@app.get("/api/profile/<int:user_id>")
def profile(user_id: int):
    if not current_user():
        return jsonify({"error": "Belum login"}), 401
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT id, username, role, invoice_note FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    if not row:
        return jsonify({"error": "Profil tidak ditemukan"}), 404
    return jsonify({"profile": dict(row)})


if __name__ == "__main__":
    init_db()
    run_lab_app(app)
