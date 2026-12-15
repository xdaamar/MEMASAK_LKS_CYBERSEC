#!/usr/bin/env python3
"""Validator mandiri paket spesifikasi BELAJAR_MEMASAK_LKS_CYBER.

Memeriksa dokumen handoff, katalog, schema, 30 paket challenge, hint bertahap,
runtime yang jujur, dan tidak adanya token flag nyata di berkas publik.

Usage:
    python3 tests/validate_spec_pack.py
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CHALLENGES = ROOT / "challenges"
SCHEMA = ROOT / "schemas" / "challenge_manifest.schema.json"
FLAG_TOKEN_RE = re.compile(r"LKS\{[A-Za-z0-9_-]{12,}\}")
REQUIRED_DOCS = [
    "README.md",
    "START_HERE_FOR_OPENCODE.md",
    "OPEN_CODE_EXECUTION_BRIEF.md",
    "assets/BRAND_AND_MICROCOPY.md",
    "challenges/CHALLENGE_CATALOG.md",
    "docs/00_AUDIT_AND_TARGET.md",
    "docs/01_LKS_2026_SKILL_MATRIX.md",
    "docs/02_CURRICULUM_30_DAYS.md",
    "docs/03_PLATFORM_ARCHITECTURE.md",
    "docs/04_CLUES_WALKTHROUGHS_SCORING.md",
    "docs/05_UI_UX_SPEC.md",
    "docs/06_RESOURCE_LIBRARY.md",
    "docs/07_OPERATIONS_AND_SAFETY.md",
    "docs/08_ACCEPTANCE_TESTS.md",
    "docs/09_RESEARCH_REFERENCES.md",
    "docs/10_IMPLEMENTATION_BACKLOG.md",
    "docs/IMPLEMENTATION_STATUS.md",
    "docs/TEST_REPORT.md",
    "SECURITY_NOTES.md",
]
EXPECTED_RUNTIME = {"artifact": 17, "service": 8, "binary": 2, "guided": 3}
GUIDED_IDS = {
    "27-boot2root-linux-cron",
    "28-boot2root-linux-sudo",
    "29-boot2root-windows-unquoted",
}

errors: list[str] = []
checks = 0


def check(condition: bool, message: str) -> bool:
    global checks
    checks += 1
    if not condition:
        errors.append(message)
    return bool(condition)


def main() -> int:
    for rel in REQUIRED_DOCS:
        path = ROOT / rel
        check(path.is_file() and path.stat().st_size > 100, f"Dokumen wajib hilang/terlalu pendek: {rel}")

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    check(set(schema["required"]) >= {"id", "day", "runtime", "flag"}, "Schema kekurangan field wajib")
    check("walkthrough_md" not in schema["properties"], "Schema tidak boleh memuat walkthrough_md")
    check("hint_bodies" not in schema["properties"], "Schema tidak boleh memuat hint_bodies")

    folders = sorted(p for p in CHALLENGES.iterdir() if p.is_dir())
    check(len(folders) == 30, f"Jumlah folder challenge {len(folders)}, seharusnya 30")
    days: list[int] = []
    ids: list[str] = []
    runtime_counts: Counter[str] = Counter()
    required_files = ("manifest.yaml", "PUBLIC_BRIEF.md", "HINTS.yaml", "WALKTHROUGH.md", "DEBRIEF.md")

    for folder in folders:
        for name in required_files:
            path = folder / name
            if not check(path.is_file() and path.stat().st_size > 0, f"{folder.name}/{name} hilang atau kosong"):
                continue
        manifest_path = folder / "manifest.yaml"
        if not manifest_path.is_file():
            continue
        manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        schema_errors = [e.message for e in validator.iter_errors(manifest)]
        check(not schema_errors, f"{folder.name}: schema error {schema_errors[:2]}")
        cid = manifest.get("id")
        ids.append(str(cid))
        check(cid == folder.name, f"id manifest tidak cocok dengan folder: {cid} != {folder.name}")
        days.append(int(manifest.get("day", 0)))
        rt = manifest.get("runtime", {})
        runtime_counts[str(rt.get("type"))] += 1
        check(str(manifest.get("slug")) in str(cid), f"slug tidak konsisten: {cid}")
        check(len(manifest.get("mitigations", [])) >= 2, f"{folder.name}: mitigasi < 2")
        check(len(manifest.get("reflection_questions", [])) >= 2, f"{folder.name}: pertanyaan refleksi < 2")
        check(str(manifest.get("safe_scope", "")).strip(), f"{folder.name}: safe_scope kosong")
        hints_doc = yaml.safe_load((folder / "HINTS.yaml").read_text(encoding="utf-8"))
        hints = hints_doc.get("hints", []) if isinstance(hints_doc, dict) else []
        check(len(hints) >= 3, f"{folder.name}: hint < 3")
        check([h.get("level") for h in hints] == list(range(1, len(hints) + 1)), f"{folder.name}: level hint tidak berurutan")
        check(len({h.get("body", "").strip() for h in hints}) == len(hints), f"{folder.name}: body hint duplikat")
        check(all(h.get("cost", 0) > 0 for h in hints), f"{folder.name}: biaya hint tidak valid")
        wt = (folder / "WALKTHROUGH.md").read_text(encoding="utf-8").strip()
        check(len(wt) > 200, f"{folder.name}: walkthrough terlalu pendek")
        check(len((folder / "DEBRIEF.md").read_text(encoding="utf-8").strip()) > 100, f"{folder.name}: debrief terlalu pendek")
        if folder.name in GUIDED_IDS:
            check(rt.get("type") == "guided", f"{folder.name}: harus runtime guided")
            check(rt.get("needs_docker") is False, f"{folder.name}: needs_docker harus false")
            check(rt.get("vm_required") is False and rt.get("vm_optional") is True, f"{folder.name}: vm flags tidak jujur")
            check(rt.get("simulator") == "boot2root_sim.py", f"{folder.name}: simulator tidak dideklarasikan")
            files = manifest.get("lab", {}).get("files", [])
            check("boot2root_sim.py" in files and "VM_GUIDE.md" in files, f"{folder.name}: berkas guided tidak lengkap")
            check("simulasi" in str(manifest.get("safe_scope", "")).lower(), f"{folder.name}: safe_scope harus menyebut simulasi")

        # Token flag nyata tidak boleh ada di berkas yang bisa dibaca peserta.
        for name in required_files:
            path = folder / name
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                match = FLAG_TOKEN_RE.search(text)
                check(match is None, f"Token flag bocor di {folder.name}/{name}: {match.group(0) if match else ''}")

    check(sorted(days) == list(range(1, 31)), f"Sehari-hari tidak lengkap/duplikat: {days}")
    check(len(set(ids)) == 30, "ID challenge duplikat")
    check(dict(runtime_counts) == EXPECTED_RUNTIME, f"Distribusi runtime {dict(runtime_counts)} != {EXPECTED_RUNTIME}")

    catalog = (CHALLENGES / "CHALLENGE_CATALOG.md").read_text(encoding="utf-8")
    for folder in folders:
        check(folder.name in catalog, f"Katalog tidak menyebut {folder.name}")

    # Dokumen handoff awal tetap ada dan README final menyebut perintah utama.
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for needle in ("scripts/setup.sh", "scripts/run.sh", "pytest", "test:ui"):
        check(needle in readme, f"README tidak menyebut {needle}")
    check((ROOT / "scripts" / "build_labs.py").is_file(), "scripts/build_labs.py hilang")
    check((ROOT / "labs" / "builder.py").is_file(), "labs/builder.py hilang")

    if errors:
        print(f"VALIDASI GAGAL: {len(errors)} masalah dari {checks + len(errors)} pemeriksaan")
        for message in errors:
            print(f"  - {message}")
        return 1
    print(f"VALIDASI LULUS: {checks} pemeriksaan, 30 challenge, runtime {dict(runtime_counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
