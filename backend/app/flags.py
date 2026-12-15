"""Flag derivation, HMAC vault, dan verifikasi constant-time.

Plaintext flag tidak pernah disimpan di vault atau attempt log.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from pathlib import Path
from typing import Any

from . import config


def derive_flag(challenge_id: str, secret: str) -> str:
    token = hmac.new(
        secret.encode("utf-8"), f"flag:{challenge_id}".encode("utf-8"), hashlib.sha256
    ).hexdigest()[:24]
    return f"LKS{{{token}}}"


def digest_flag(challenge_id: str, flag: str, secret: str) -> str:
    return hmac.new(
        secret.encode("utf-8"),
        f"verify:{challenge_id}:{flag}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def write_vault(challenge_ids: list[str], secret: str, data_dir: Path | None = None) -> Path:
    data_dir = data_dir or config.get_data_dir()
    data_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "algorithm": "HMAC-SHA256",
        "challenges": {
            cid: digest_flag(cid, derive_flag(cid, secret), secret)
            for cid in sorted(challenge_ids)
        },
    }
    path = data_dir / "flags.json"
    tmp = path.with_suffix(".json.tmp")
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
    os.replace(tmp, path)
    return path


def load_vault(data_dir: Path | None = None) -> dict[str, Any]:
    data_dir = data_dir or config.get_data_dir()
    path = data_dir / "flags.json"
    if not path.exists():
        return {"version": 1, "algorithm": "HMAC-SHA256", "challenges": {}}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def verify_flag(challenge_id: str, submitted: str, secret: str, vault: dict[str, Any] | None = None) -> bool:
    if not isinstance(submitted, str):
        return False
    cleaned = submitted.strip()
    if not cleaned or len(cleaned) > 256:
        return False
    vault = vault if vault is not None else load_vault()
    expected = vault.get("challenges", {}).get(challenge_id)
    if not expected:
        return False
    computed = digest_flag(challenge_id, cleaned, secret)
    return hmac.compare_digest(computed, expected)
