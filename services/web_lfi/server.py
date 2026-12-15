"""Lab 08 — Gateway dokumen dengan celah path traversal / LFI."""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import data_dir, get_flag, lab_app, public_dir, run_lab_app  # noqa: E402

from flask import Response, jsonify, request  # noqa: E402

app = lab_app("web_lfi")
PUBLIC = public_dir()
PRIVATE = data_dir()


def init_flag_file() -> None:
    secret_dir = PRIVATE / "secret"
    secret_dir.mkdir(parents=True, exist_ok=True)
    (secret_dir / "flag.txt").write_text(get_flag() + "\n", encoding="utf-8")


INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Gateway Dokumen</title></head><body>
<h1>Gateway Dokumen Internal</h1>
<p>Ambil dokumen: <code>GET /api/files?name=welcome.txt</code></p>
<ul><li>welcome.txt</li><li>panduan.txt</li></ul>
</body></html>"""


@app.get("/")
def index():
    return INDEX_HTML


@app.get("/api/files")
def files():
    name = request.args.get("name", "welcome.txt")
    # SENGAJA RENTAN: path pengguna digabung tanpa validasi traversal.
    target = os.path.join(str(PUBLIC), name)
    try:
        with open(target, "r", encoding="utf-8", errors="replace") as handle:
            content = handle.read()
    except OSError:
        return jsonify({"error": "Dokumen tidak ditemukan", "requested": name}), 404
    return Response(content, mimetype="text/plain")


if __name__ == "__main__":
    init_flag_file()
    run_lab_app(app)
