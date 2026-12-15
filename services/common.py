"""Helper bersama untuk layanan lab lokal (Flask). Semua layanan bind 127.0.0.1."""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, jsonify


def lab_app(name: str) -> Flask:
    app = Flask(name)
    app.config["JSON_SORT_KEYS"] = False
    app.json.ensure_ascii = False

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "ok", "lab": name})

    return app


def run_lab_app(app: Flask) -> None:
    host = os.environ.get("LAB_HOST", "127.0.0.1")
    if host != "127.0.0.1":
        raise SystemExit("Layanan lab hanya boleh bind ke 127.0.0.1")
    port = int(os.environ["LAB_PORT"])
    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False, threaded=True)


def data_dir() -> Path:
    path = Path(os.environ["LAB_DATA_DIR"])
    path.mkdir(parents=True, exist_ok=True)
    return path


def public_dir() -> Path:
    return Path(os.environ["LAB_PUBLIC_DIR"])


def get_flag() -> str:
    return os.environ.get("LAB_FLAG", "LKS{flag_tidak_tersedia}")
