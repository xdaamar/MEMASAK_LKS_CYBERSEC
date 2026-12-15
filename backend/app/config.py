"""Konfigurasi server-side. Secret dan path runtime tidak pernah dikirim ke frontend."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT_DIR / "schemas" / "challenge_manifest.schema.json"
CHALLENGES_DIR = ROOT_DIR / "challenges"
SERVICES_DIR = ROOT_DIR / "services"
FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"
MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"
DOCS_DIR = ROOT_DIR / "docs"


def get_data_dir() -> Path:
    raw = os.environ.get("LKS_DATA_DIR")
    path = Path(raw).expanduser() if raw else ROOT_DIR / "data"
    return path.resolve()


def ensure_data_dirs() -> Path:
    data = get_data_dir()
    for sub in ("build", "workspaces"):
        (data / sub).mkdir(parents=True, exist_ok=True)
    return data


def get_db_path() -> Path:
    return get_data_dir() / "app.db"


def get_vault_path() -> Path:
    return get_data_dir() / "flags.json"


def get_secret_path() -> Path:
    return get_data_dir() / "flag_secret.key"


def get_flag_secret() -> str:
    """Ambil secret server-side dari env atau buat file 0600 secara lokal."""
    env_secret = os.environ.get("LKS_FLAG_SECRET")
    if env_secret:
        return env_secret
    path = get_secret_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        value = path.read_text(encoding="utf-8").strip()
        if value:
            return value
    value = secrets.token_hex(32)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(value + "\n")
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return value


def get_chromium_path() -> str | None:
    env_path = os.environ.get("CHROMIUM_PATH")
    if env_path and Path(env_path).exists():
        return env_path
    for candidate in ("/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome"):
        if Path(candidate).exists():
            return candidate
    return None


def get_node_path() -> str | None:
    env_path = os.environ.get("LKS_NODE_BIN")
    if env_path and Path(env_path).exists():
        return env_path
    local = Path.home() / ".local" / "node" / "bin" / "node"
    if local.exists():
        return str(local)
    import shutil

    return shutil.which("node")
