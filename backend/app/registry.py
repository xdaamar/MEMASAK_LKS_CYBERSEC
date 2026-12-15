"""Challenge registry: baca dan validasi metadata YAML dari folder challenges/."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from . import config

_FLAG_TOKEN_RE = re.compile(r"LKS\{[A-Za-z0-9_-]{12,}\}")
_CACHE: dict[str, dict[str, Any]] | None = None


class RegistryError(RuntimeError):
    pass


def _load_schema() -> dict[str, Any]:
    with config.SCHEMA_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _read_text(path: Path) -> str:
    if not path.is_file():
        raise RegistryError(f"File challenge tidak ditemukan: {path}")
    return path.read_text(encoding="utf-8").strip() + "\n"


def _load_hints(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise RegistryError(f"HINTS tidak ditemukan: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("hints"), list):
        raise RegistryError(f"HINTS tidak valid: {path}")
    hints = data["hints"]
    if len(hints) < 3:
        raise RegistryError(f"HINTS minimal 3 level: {path}")
    cleaned: list[dict[str, Any]] = []
    for index, hint in enumerate(hints, start=1):
        if not isinstance(hint, dict):
            raise RegistryError(f"Hint {index} tidak valid: {path}")
        if hint.get("level") != index:
            raise RegistryError(f"Level hint harus berurutan ({index}): {path}")
        if not isinstance(hint.get("title"), str) or not hint["title"].strip():
            raise RegistryError(f"Judul hint {index} kosong: {path}")
        if not isinstance(hint.get("body"), str) or len(hint["body"].strip()) < 10:
            raise RegistryError(f"Body hint {index} terlalu pendek: {path}")
        if not isinstance(hint.get("cost"), int) or hint["cost"] < 0:
            raise RegistryError(f"Biaya hint {index} tidak valid: {path}")
        cleaned.append(
            {
                "level": hint["level"],
                "title": hint["title"].strip(),
                "body": hint["body"].strip(),
                "cost": hint["cost"],
            }
        )
    return cleaned


def load_registry(force: bool = False) -> dict[str, dict[str, Any]]:
    global _CACHE
    if _CACHE is not None and not force:
        return _CACHE
    if not config.CHALLENGES_DIR.is_dir():
        raise RegistryError(f"Folder challenges tidak ditemukan: {config.CHALLENGES_DIR}")
    schema = _load_schema()
    validator = Draft202012Validator(schema)
    registry: dict[str, dict[str, Any]] = {}
    for folder in sorted(p for p in config.CHALLENGES_DIR.iterdir() if p.is_dir()):
        manifest_path = folder / "manifest.yaml"
        if not manifest_path.is_file():
            continue
        manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        errors = sorted(validator.iter_errors(manifest), key=lambda e: list(e.path))
        if errors:
            messages = "; ".join(f"{'/'.join(map(str, e.path))}: {e.message}" for e in errors)
            raise RegistryError(f"Manifest {manifest_path} tidak valid: {messages}")
        cid = manifest["id"]
        if cid in registry:
            raise RegistryError(f"ID challenge duplikat: {cid}")
        if folder.name != cid:
            raise RegistryError(f"Nama folder {folder.name} harus sama dengan id {cid}")
        if manifest["day"] in {c["day"] for c in registry.values()}:
            raise RegistryError(f"Day duplikat: {manifest['day']}")
        brief_md = _read_text(folder / manifest["brief_file"])
        walkthrough_md = _read_text(folder / manifest["walkthrough_file"])
        debrief_md = _read_text(folder / manifest["debrief_file"])
        hints = _load_hints(folder / manifest["hints_file"])
        if len(hints) < 3:
            raise RegistryError(f"Hint kurang dari 3: {cid}")
        # Tidak boleh ada token flag nyata yang bocor di metadata/hint/brief.
        for label, text in (
            ("manifest", manifest_path.read_text(encoding="utf-8")),
            ("brief", brief_md),
            ("hints", (folder / manifest["hints_file"]).read_text(encoding="utf-8")),
        ):
            if _FLAG_TOKEN_RE.search(text):
                raise RegistryError(f"Token flag terdeteksi di {label} publik challenge {cid}")
        entry = dict(manifest)
        entry["dir"] = str(folder)
        entry["brief_md"] = brief_md
        entry["walkthrough_md"] = walkthrough_md
        entry["debrief_md"] = debrief_md
        entry["hints"] = hints
        entry["hint_count"] = len(hints)
        entry["hint_costs"] = [h["cost"] for h in hints]
        registry[cid] = entry
    if len(registry) != 30:
        raise RegistryError(f"Harus ada 30 challenge terdaftar, ditemukan {len(registry)}")
    _CACHE = registry
    return registry


def get_challenge(challenge_id: str) -> dict[str, Any]:
    reg = load_registry()
    if challenge_id not in reg:
        raise KeyError(challenge_id)
    return reg[challenge_id]


def ordered_challenges() -> list[dict[str, Any]]:
    return sorted(load_registry().values(), key=lambda c: (c["day"], c["id"]))


def clear_cache() -> None:
    global _CACHE
    _CACHE = None
