"""Lab 14 — Token AES-CBC tanpa integritas; celah CBC bit-flipping."""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import get_flag, lab_app, run_lab_app  # noqa: E402

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes  # noqa: E402
from flask import jsonify, request  # noqa: E402

app = lab_app("crypto_aes_cbc")
FLAG = get_flag()
KEY = hashlib.sha256(b"kunci-lab-aes-cbc-cbc").digest()
PLAINTEXT = b"role=guest;;;;;;scope=read_only!"
assert len(PLAINTEXT) == 32


def encrypt(iv: bytes, plaintext: bytes) -> bytes:
    encryptor = Cipher(algorithms.AES(KEY), modes.CBC(iv)).encryptor()
    return encryptor.update(plaintext) + encryptor.finalize()


def decrypt(iv: bytes, ciphertext: bytes) -> bytes:
    decryptor = Cipher(algorithms.AES(KEY), modes.CBC(iv)).decryptor()
    return decryptor.update(ciphertext) + decryptor.finalize()


INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Token Layanan</title></head><body>
<h1>Layanan Token Sesi</h1>
<p><code>GET /api/token</code> mengembalikan <code>iv</code> dan <code>ciphertext</code> (hex).</p>
<p><code>GET /api/flag?iv=...&amp;ciphertext=...</code> hanya untuk token dengan peran admin.</p>
</body></html>"""


@app.get("/")
def index():
    return INDEX_HTML


@app.get("/api/token")
def token():
    iv = os.urandom(16)
    ciphertext = encrypt(iv, PLAINTEXT)
    return jsonify({"iv": iv.hex(), "ciphertext": ciphertext.hex(), "cipher": "AES-128-CBC"})


@app.route("/api/flag", methods=["GET", "POST"])
def flag():
    payload = request.get_json(silent=True) or request.form
    iv_hex = payload.get("iv") or request.args.get("iv", "")
    ct_hex = payload.get("ciphertext") or request.args.get("ciphertext", "")
    try:
        iv = bytes.fromhex(iv_hex)
        ciphertext = bytes.fromhex(ct_hex)
        if len(iv) != 16 or len(ciphertext) != 32:
            raise ValueError("panjang")
        plaintext = decrypt(iv, ciphertext)
    except Exception:  # noqa: BLE001
        return jsonify({"error": "Token tidak valid"}), 400
    if not plaintext.startswith(b"role=admin"):
        return (
            jsonify(
                {
                    "error": "Peran bukan admin",
                    "role": plaintext[:10].decode("latin-1"),
                }
            ),
            403,
        )
    return jsonify({"peran": "admin", "flag": FLAG})


if __name__ == "__main__":
    run_lab_app(app)
