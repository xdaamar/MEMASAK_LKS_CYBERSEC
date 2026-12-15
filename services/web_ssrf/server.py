"""Lab 26 — URL preview dengan celah SSRF ke endpoint metadata internal."""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import get_flag, lab_app, run_lab_app  # noqa: E402

from flask import jsonify, request  # noqa: E402

app = lab_app("web_ssrf")
FLAG = get_flag()
INTERNAL_HEADER = "dapur-preview-internal"


def is_loopback_host(host: str | None) -> bool:
    if not host:
        return False
    host = host.lower().strip("[]")
    return host in {"127.0.0.1", "localhost", "::1"}


INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>URL Preview</title></head><body>
<h1>URL Preview</h1>
<p>POST <code>/api/fetch</code> JSON <code>{"url": "..."}</code>. Egress internet dinonaktifkan;
hanya alamat loopback yang diizinkan di lab ini.</p>
</body></html>"""


@app.get("/")
def index():
    return INDEX_HTML


@app.post("/api/fetch")
def fetch():
    payload = request.get_json(silent=True) or request.form
    raw_url = payload.get("url")
    if not isinstance(raw_url, str) or not raw_url.strip():
        return jsonify({"error": "Field url wajib diisi"}), 400
    parsed = urllib.parse.urlparse(raw_url.strip())
    if parsed.scheme not in ("http", "https"):
        return jsonify({"error": "Skema tidak didukung"}), 400
    if not is_loopback_host(parsed.hostname):
        return jsonify({"error": "Egress dinonaktifkan: hanya host loopback yang diizinkan"}), 400
    req = urllib.request.Request(
        raw_url.strip(),
        headers={
            "User-Agent": "DapurPreview/1.0",
            "X-Internal-Client": INTERNAL_HEADER,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=2.5) as resp:  # noqa: S310 - loopback only
            body = resp.read(65536).decode("utf-8", "replace")
            status = resp.status
            content_type = resp.headers.get("Content-Type", "text/plain")
    except urllib.error.HTTPError as exc:
        body = exc.read(4096).decode("utf-8", "replace")
        return jsonify({"status": exc.code, "body": body, "upstream_error": True}), 502
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": f"Gagal mengambil URL: {type(exc).__name__}"}), 502
    return jsonify({"status": status, "content_type": content_type, "body": body})


@app.get("/internal/metadata")
def internal_metadata():
    # Hanya pemanggil internal (fetcher) yang menambahkan header ini.
    if request.headers.get("X-Internal-Client") != INTERNAL_HEADER:
        return jsonify({"error": "Akses internal ditolak"}), 403
    return jsonify(
        {
            "service": "metadata",
            "environment": "lab-sandbox",
            "host": "127.0.0.1",
            "secret_flag": FLAG,
        }
    )


if __name__ == "__main__":
    run_lab_app(app)
