"""Lab 06 — Login internal dengan celah SQL injection (SQLite)."""

from __future__ import annotations

import secrets
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import data_dir, get_flag, lab_app, run_lab_app  # noqa: E402

from flask import jsonify, request  # noqa: E402

app = lab_app("web_sqli")
DB_PATH = data_dir() / "login.db"
FLAG = get_flag()


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            note TEXT NOT NULL
        );
        """
    )
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO users (id, username, password, role, note) VALUES (?, ?, ?, ?, ?)",
            [
                (1, "admin", "Adm1n-" + secrets.token_hex(12), "admin", "Rahasia admin: " + FLAG),
                (2, "peserta", "peserta123", "peserta", "Selamat belajar, jangan lupa refleksi."),
            ],
        )
        conn.commit()
    conn.close()


INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Sistem Login Internal</title></head><body>
<h1>Sistem Login Internal</h1>
<p>POST <code>/api/login</code> dengan JSON atau form <code>username</code> dan <code>password</code>.</p>
<p>Akun demo: <code>peserta</code> / <code>peserta123</code>.</p>
</body></html>"""


@app.get("/")
def index():
    return INDEX_HTML


@app.post("/api/login")
def login():
    payload = request.get_json(silent=True) or request.form
    username = payload.get("username") or ""
    password = payload.get("password") or ""
    # SENGAJA RENTAN: string interpolation langsung ke SQL.
    query = (
        "SELECT id, username, role, note FROM users "
        f"WHERE username = '{username}' AND password = '{password}'"
    )
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        row = conn.execute(query).fetchone()
        conn.close()
    except sqlite3.Error:
        return jsonify({"authenticated": False, "error": "Query error"}), 400
    if not row:
        return jsonify({"authenticated": False, "error": "Username atau password salah"}), 401
    return jsonify(
        {
            "authenticated": True,
            "user": {
                "id": row["id"],
                "username": row["username"],
                "role": row["role"],
                "note": row["note"],
            },
        }
    )


if __name__ == "__main__":
    init_db()
    run_lab_app(app)
