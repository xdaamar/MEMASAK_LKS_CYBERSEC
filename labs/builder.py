"""Builder 30 challenge: artefak reproducible, vault flag, kompilasi binary."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from .builders import (
    binary_re,
    crypto,
    defensive_misc,
    forensics,
    guided,
    hardening,
    services_public,
)
from .builders.common import BuildContext

BUILD_VERSION = 4

BUILDERS = {
    "01-linux-ssh-sudo-audit": hardening.build_01,
    "02-linux-suid-triage": hardening.build_02,
    "03-windows-service-baseline": hardening.build_03,
    "04-ad-acl-posture": hardening.build_04,
    "05-web-idor-invoice": services_public.build_05,
    "06-web-sqli-login": services_public.build_06,
    "07-web-ssti-preview": services_public.build_07,
    "08-web-lfi-gateway": services_public.build_08,
    "09-web-xss-guestbook": services_public.build_09,
    "10-web-jwt-weak-secret": services_public.build_10,
    "11-crypto-vigenere-crib": crypto.build_11,
    "12-crypto-xor-repeating": crypto.build_12,
    "13-crypto-rsa-low-exponent": crypto.build_13,
    "14-crypto-aes-cbc-bitflip": services_public.build_14,
    "15-forensics-disk-carving": forensics.build_15,
    "16-forensics-pcap-dns-exfil": forensics.build_16,
    "17-forensics-web-log-timeline": forensics.build_17,
    "18-forensics-windows-artifacts": forensics.build_18,
    "19-binary-stack-bof": binary_re.build_19,
    "20-binary-format-string": binary_re.build_20,
    "21-re-license-binary": binary_re.build_21,
    "22-re-python-bytecode": binary_re.build_22,
    "23-defensive-phishing-script": defensive_misc.build_23,
    "24-defensive-webshell-ir": defensive_misc.build_24,
    "25-misc-stego-png-zip": defensive_misc.build_25,
    "26-web-ssrf-preview": services_public.build_26,
    "27-boot2root-linux-cron": guided.build_27,
    "28-boot2root-linux-sudo": guided.build_28,
    "29-boot2root-windows-unquoted": guided.build_29,
    "30-misc-password-cracking": defensive_misc.build_30,
}


def _secret_hash(secret: str) -> str:
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()[:16]


def _meta_path(data_dir: Path, cid: str) -> Path:
    return data_dir / "build" / cid / "meta.json"


def _is_valid(data_dir: Path, cid: str, secret: str) -> bool:
    meta_path = _meta_path(data_dir, cid)
    public = data_dir / "build" / cid / "public"
    if not meta_path.is_file() or not public.is_dir():
        return False
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception:
        return False
    return meta.get("build_version") == BUILD_VERSION and meta.get("secret_hash") == _secret_hash(secret)


def build_all(force: bool = False, only: set[str] | None = None) -> list[str]:
    from backend.app import config, flags, registry

    data_dir = config.ensure_data_dirs()
    secret = config.get_flag_secret()
    challenges = registry.ordered_challenges()
    ids = [ch["id"] for ch in challenges]
    missing_builders = [cid for cid in ids if cid not in BUILDERS]
    if missing_builders:
        raise RuntimeError(f"Builder belum ada untuk: {missing_builders}")
    flags.write_vault(ids, secret, data_dir)

    built: list[str] = []
    for ch in challenges:
        cid = ch["id"]
        if only is not None and cid not in only:
            continue
        if not force and _is_valid(data_dir, cid, secret):
            continue
        build_dir = data_dir / "build" / cid
        if build_dir.exists():
            shutil.rmtree(build_dir)
        public = build_dir / "public"
        private = build_dir / "private"
        public.mkdir(parents=True, exist_ok=True)
        private.mkdir(parents=True, exist_ok=True)
        ctx = BuildContext(
            cid=cid,
            flag=flags.derive_flag(cid, secret),
            public=public,
            private=private,
            data_dir=data_dir,
            secret=secret,
            root=config.ROOT_DIR,
        )
        BUILDERS[cid](ctx)
        expected = list(ch["lab"]["files"])
        missing = [name for name in expected if not (public / name).is_file()]
        if missing:
            raise RuntimeError(f"Builder {cid} tidak menghasilkan file yang dideklarasikan: {missing}")
        meta = {
            "build_version": BUILD_VERSION,
            "secret_hash": _secret_hash(secret),
            "challenge_id": cid,
            "files": sorted(p.name for p in public.iterdir() if p.is_file()),
        }
        (build_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        built.append(cid)
    return built


def ensure_all_built() -> None:
    from backend.app import config, registry

    data_dir = config.ensure_data_dirs()
    secret = config.get_flag_secret()
    challenges = registry.ordered_challenges()
    ids = [ch["id"] for ch in challenges]
    flags_mod = __import__("backend.app.flags", fromlist=["write_vault"])
    vault_path = data_dir / "flags.json"
    need_vault = not vault_path.is_file()
    if not need_vault:
        try:
            vault = json.loads(vault_path.read_text(encoding="utf-8"))
            need_vault = set(ids) - set(vault.get("challenges", {}).keys())
        except Exception:
            need_vault = True
    invalid = [cid for cid in ids if not _is_valid(data_dir, cid, secret)]
    if need_vault or invalid:
        build_all(force=False, only=set(invalid) if invalid else None)
        if need_vault:
            flags_mod.write_vault(ids, secret, data_dir)


def ensure_challenge_built(cid: str) -> None:
    from backend.app import config

    data_dir = config.ensure_data_dirs()
    secret = config.get_flag_secret()
    if not _is_valid(data_dir, cid, secret):
        build_all(force=False, only={cid})
