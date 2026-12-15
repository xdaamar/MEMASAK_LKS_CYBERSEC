"""Lab 07 — Preview invoice dengan celah Server-Side Template Injection (Jinja2)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import lab_app, run_lab_app  # noqa: E402

from flask import jsonify, render_template_string, request  # noqa: E402

app = lab_app("web_ssti")

INDEX_HTML = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<title>Preview Invoice</title></head><body>
<h1>Preview Invoice</h1>
<p>POST <code>/api/preview</code> JSON <code>{"template": "Halo {{ nama }}"}</code>.</p>
<p>Variabel tersedia: <code>nama</code>, <code>layanan</code>, <code>tahun</code>.</p>
</body></html>"""


@app.get("/")
def index():
    return INDEX_HTML


@app.post("/api/preview")
def preview():
    payload = request.get_json(silent=True) or request.form
    template = payload.get("template")
    if not isinstance(template, str) or not template.strip():
        return jsonify({"error": "Field template wajib diisi"}), 400
    if len(template) > 4000:
        return jsonify({"error": "Template terlalu panjang"}), 400
    context = {"nama": "Peserta", "layanan": "Dapur LKS", "tahun": 2026}
    try:
        # SENGAJA RENTAN: template dari pengguna dirender tanpa sandbox.
        rendered = render_template_string(template, **context)
    except Exception as exc:  # noqa: BLE001
        return jsonify({"error": f"Template error: {type(exc).__name__}"}), 400
    return jsonify({"rendered": rendered})


if __name__ == "__main__":
    run_lab_app(app)
