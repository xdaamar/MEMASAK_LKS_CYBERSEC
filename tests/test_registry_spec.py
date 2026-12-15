"""Validasi paket challenge, registry, dan kontrak runtime 30 challenge."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
CHALLENGES = ROOT / "challenges"
SCHEMA_PATH = ROOT / "schemas" / "challenge_manifest.schema.json"
FLAG_TOKEN_RE = re.compile(r"LKS\{[A-Za-z0-9_-]{12,}\}")

EXPECTED_TYPES = {
    **{f"{d:02d}": None for d in range(1, 31)},
}
SERVICE_IDS = {
    "05-web-idor-invoice",
    "06-web-sqli-login",
    "07-web-ssti-preview",
    "08-web-lfi-gateway",
    "09-web-xss-guestbook",
    "10-web-jwt-weak-secret",
    "14-crypto-aes-cbc-bitflip",
    "26-web-ssrf-preview",
}
BINARY_IDS = {"19-binary-stack-bof", "20-binary-format-string"}
GUIDED_IDS = {
    "27-boot2root-linux-cron",
    "28-boot2root-linux-sudo",
    "29-boot2root-windows-unquoted",
}


def _manifest_dirs():
    return sorted(p for p in CHALLENGES.iterdir() if p.is_dir())


def test_exactly_30_challenge_folders_with_required_files():
    dirs = _manifest_dirs()
    assert len(dirs) == 30
    for folder in dirs:
        for name in ("manifest.yaml", "PUBLIC_BRIEF.md", "HINTS.yaml", "WALKTHROUGH.md", "DEBRIEF.md"):
            path = folder / name
            assert path.is_file(), f"{folder.name}/{name} hilang"
            assert path.read_text(encoding="utf-8").strip(), f"{folder.name}/{name} kosong"


def test_all_manifests_validate_against_schema():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)
    ids = []
    days = []
    for folder in _manifest_dirs():
        manifest = yaml.safe_load((folder / "manifest.yaml").read_text(encoding="utf-8"))
        errors = list(validator.iter_errors(manifest))
        assert not errors, f"{folder.name}: {[e.message for e in errors]}"
        assert manifest["id"] == folder.name
        ids.append(manifest["id"])
        days.append(manifest["day"])
    assert sorted(days) == list(range(1, 31))
    assert len(set(ids)) == 30


def test_registry_loads_and_classifies_runtimes():
    from backend.app import registry

    registry.clear_cache()
    challenges = registry.ordered_challenges()
    assert len(challenges) == 30
    assert [c["day"] for c in challenges] == list(range(1, 31))
    by_type = Counter(c["runtime"]["type"] for c in challenges)
    assert by_type == {"artifact": 17, "service": 8, "binary": 2, "guided": 3}
    for c in challenges:
        cid = c["id"]
        t = c["runtime"]["type"]
        if cid in SERVICE_IDS:
            assert t == "service"
        elif cid in BINARY_IDS:
            assert t == "binary"
        elif cid in GUIDED_IDS:
            assert t == "guided"
        else:
            assert t == "artifact"
        assert c["hint_count"] >= 3
        assert len(c["hints"]) == c["hint_count"] == len(c["hint_costs"])
        assert all(h["cost"] > 0 for h in c["hints"])
        assert c["mitigations"], cid
        assert len(c["reflection_questions"]) >= 2, cid
        assert c["safe_scope"].strip(), cid
        assert len(c["walkthrough_md"]) > 200, cid
        assert c["debrief_md"].strip(), cid


def test_guided_runtime_is_honest_about_simulation():
    from backend.app import registry

    for cid in GUIDED_IDS:
        ch = registry.get_challenge(cid)
        rt = ch["runtime"]
        assert rt["vm_required"] is False
        assert rt["vm_optional"] is True
        assert rt["needs_docker"] is False
        assert rt["exposure"] == "none"
        assert rt["simulator"] == "boot2root_sim.py"
        text = (ch["brief_md"] + ch["walkthrough_md"] + ch["safe_scope"]).lower()
        assert "simulasi" in text or "simulator" in text
        assert "vm" in text
        assert "boot2root_sim.py" in ch["lab"]["files"]
        assert "VM_GUIDE.md" in ch["lab"]["files"]


def test_public_challenge_text_never_contains_real_flag_token():
    for folder in _manifest_dirs():
        for name in ("manifest.yaml", "PUBLIC_BRIEF.md", "HINTS.yaml", "DEBRIEF.md", "WALKTHROUGH.md"):
            text = (folder / name).read_text(encoding="utf-8")
            match = FLAG_TOKEN_RE.search(text)
            # Placeholder LKS{...} / LKS{token} tidak match; token 12+ char dianggap bocor.
            assert not match, f"Token flag di {folder.name}/{name}: {match.group(0)}"


def test_every_challenge_has_at_least_three_progressive_hints():
    for folder in _manifest_dirs():
        hints_doc = yaml.safe_load((folder / "HINTS.yaml").read_text(encoding="utf-8"))
        hints = hints_doc["hints"]
        assert len(hints) >= 3
        assert [h["level"] for h in hints] == list(range(1, len(hints) + 1))
        bodies = [h["body"].strip() for h in hints]
        assert len(set(bodies)) == len(bodies)
        assert all(len(h["title"].strip()) >= 3 and len(h["body"].strip()) >= 20 for h in hints)


def test_manifest_does_not_leak_solution_fields_to_public_contract():
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    props = set(schema["properties"].keys())
    assert {"walkthrough_md", "hint_bodies", "flag_value", "flag_digest"} & props == set()
    for folder in _manifest_dirs():
        manifest = yaml.safe_load((folder / "manifest.yaml").read_text(encoding="utf-8"))
        assert set(manifest) <= props
        assert set(manifest["flag"]) == {"format", "description"}


def test_manifest_paths_referenced_by_registry_exist():
    from backend.app import registry

    for c in registry.ordered_challenges():
        folder = Path(c["dir"])
        for key in ("hints_file", "brief_file", "walkthrough_file", "debrief_file"):
            assert (folder / c[key]).is_file(), f"{c['id']}: {key}"


def test_runtime_service_metadata_consistent():
    from backend.app import config, registry

    for c in registry.ordered_challenges():
        rt = c["runtime"]
        if rt["type"] in ("service", "binary"):
            assert rt["exposure"] in ("http", "tcp")
            assert rt["service"], c["id"]
            assert (config.SERVICES_DIR / rt["service"]).is_file(), f"{c['id']}: service {rt['service']}"
            assert rt["health"] is not None, c["id"]
        if rt["type"] == "binary":
            assert rt["binary_name"], c["id"]
            assert rt["exposure"] == "tcp"


@pytest.mark.parametrize("filename", ["docs/00_AUDIT_AND_TARGET.md", "START_HERE_FOR_OPENCODE.md"])
def test_handoff_documents_present(filename):
    assert (ROOT / filename).is_file()
