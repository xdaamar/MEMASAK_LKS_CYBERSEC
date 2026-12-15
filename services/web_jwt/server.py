"""Lab 10 — Aplikasi JWT HS256 dengan secret lemah dari wordlist."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import get_flag, lab_app, run_lab_app  # noqa: E402
from wordlist import JWT_SECRET, WORDLIST  # noqa: E402

from flask import jsonify, request  # noqa: E402

app = lab_app("web_jwt")
FLAG = get_flag()
_ = WORDLIST  # wordlist dipublikasikan sebagai artefak


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64url_decode(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def sign(message: str, secret: str) -> str:
    return b64url(hmac.new(secret.encode("utf-8"), message.encode("utf-8"), hashlib.sha256).digest())


def encode_jwt(payload: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    h = b64url(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p = b64url(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    return f"{h}.{p}.{sign(h + '.' + p, JWT_SECRET)}"


def decode_jwt(token: str) -> dict | None:
    try:
        h, p, s = token.split(".")
        expected = sign(h + "." + p, JWT_SECRET)
        if not hmac.compare_digest(expected, s):
            return None
        header = json.loads(b64url_decode(h))
        payload = json.loads(b64url_decode(p))
        if header.get("alg") != "HS256":
            return None
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:  # noqa: BLE001
        return None


def bearer_token() -> str:
    auth = request.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return ""


INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Portal Siswa</title></head><body>
<h1>Portal Siswa</h1>
<p>POST <code>/api/login</code> JSON <code>{"username":"siswa","password":"siswa123"}</code>.</p>
<p>Endpoint: <code>/api/me</code>, <code>/api/admin</code> (butuh token Bearer).</p>
</body></html>"""


@app.get("/")
def index():
    return INDEX_HTML


@app.post("/api/login")
def login():
    payload = request.get_json(silent=True) or request.form
    if (payload.get("username"), payload.get("password")) != ("siswa", "siswa123"):
        return jsonify({"error": "Kredensial salah"}), 401
    token = encode_jwt(
        {"sub": "siswa", "role": "user", "iat": int(time.time()), "exp": int(time.time()) + 3600}
    )
    return jsonify({"token": token, "token_type": "Bearer"})


@app.get("/api/me")
def me():
    claims = decode_jwt(bearer_token())
    if not claims:
        return jsonify({"error": "Token tidak valid"}), 401
    return jsonify({"claims": claims})


@app.get("/api/admin")
def admin():
    claims = decode_jwt(bearer_token())
    if not claims:
        return jsonify({"error": "Token tidak valid"}), 401
    if claims.get("role") != "admin":
        return jsonify({"error": "Akses ditolak: butuh role admin"}), 403
    return jsonify({"admin": True, "flag": FLAG})


if __name__ == "__main__":
    run_lab_app(app)
