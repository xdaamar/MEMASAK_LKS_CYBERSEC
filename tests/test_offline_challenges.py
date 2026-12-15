"""Solve test 20 challenge offline/guided lewat artefak workspace peserta + submit API.

Mencakup hardening (01–04), crypto offline (11–13), forensics (15–18),
RE/misc/defensive (21–25, 30), dan 3 simulator Boot2Root (27–29).
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import marshal
import re
import struct
import subprocess
import sys
import types
import zipfile
from pathlib import Path

import pytest
from scapy.all import DNSQR, rdpcap

FLAG_RE = re.compile(r"LKS\{[A-Za-z0-9_:-]+\}")


def _flag(text: str) -> str:
    match = FLAG_RE.search(text)
    assert match, f"Flag tidak ditemukan: {text[:300]!r}"
    return match.group(0)


def _prepare(client, cid: str, workspace_dir) -> Path:
    r = client.post(f"/api/challenges/{cid}/lab/start")
    assert r.status_code == 200, r.text
    ws = workspace_dir(cid)
    assert ws.is_dir()
    return ws


def _submit(client, cid: str, flag: str, base_points: int) -> None:
    r = client.post(f"/api/challenges/{cid}/submit", json={"flag": flag})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["correct"] is True, (cid, flag, body)
    assert body["status"] == "solved"
    assert body["score"] == base_points


HARDENING = {
    "01-linux-ssh-sudo-audit": ["C01", "C02", "C06", "C08"],
    "02-linux-suid-triage": ["C01", "C02", "C03", "C07"],
    "03-windows-service-baseline": ["C01", "C03", "C04", "C05"],
    "04-ad-acl-posture": ["C01", "C02", "C03", "C04"],
}


def _base_points(cid: str) -> int:
    from backend.app import registry

    ch = registry.get_challenge(cid)
    expected = {"easy": 100, "medium": 200, "hard": 300}[ch["difficulty"]]
    assert ch["base_points"] == expected
    return ch["base_points"]


@pytest.mark.parametrize("cid", sorted(HARDENING))
def test_hardening_audit_challenges(client, workspace_dir, cid, expected_flag):
    noncompliant = HARDENING[cid]
    base = _base_points(cid)
    ws = _prepare(client, cid, workspace_dir)
    baseline = (ws / "baseline.md").read_text(encoding="utf-8")
    assert "C01" in baseline and "C08" in baseline
    # Delapan file token ada; hanya token kontrol non-compliant yang digabung.
    token_files = sorted(ws.glob("token_C*.txt"))
    assert len(token_files) == 8
    fragment = "".join((ws / f"token_{control}.txt").read_text(encoding="utf-8").strip() for control in noncompliant)
    flag = f"LKS{{{fragment}}}"
    assert flag == expected_flag(cid)
    _submit(client, cid, flag, base)


def solve_11(ws: Path) -> str:
    ct = (ws / "ciphertext.txt").read_text(encoding="utf-8")
    sample = (ws / "sample_header.txt").read_text(encoding="utf-8")
    crib = re.sub(r"[^A-Z]", "", sample.strip().splitlines()[-1])
    assert crib.startswith("LAPORANRAHASIAHARIAN")
    first_letters = [c for c in ct.splitlines()[0] if c.isalpha()]
    key_full = "".join(chr((ord(c) - ord(p)) % 26 + 65) for c, p in zip(first_letters, crib))
    key = key_full[:5]
    assert len(set(key_full)) == 1 or key_full == key * (len(crib) // len(key)) + key[: len(crib) % len(key)]
    out = []
    idx = 0
    for ch in ct:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 - (ord(key[idx % len(key)]) - 65)) % 26 + 65))
            idx += 1
        else:
            out.append(ch)
    return _flag("".join(out))


def solve_12(ws: Path) -> str:
    ct = (ws / "ciphertext.bin").read_bytes()
    prefix = (ws / "known_prefix.txt").read_bytes()
    recovered = bytes(a ^ b for a, b in zip(ct, prefix))
    # known_prefix bisa lebih panjang dari kunci; cari periode terkecil.
    key = None
    for period in range(1, len(recovered) + 1):
        if all(recovered[i] == recovered[i % period] for i in range(len(recovered))):
            key = recovered[:period]
            break
    assert key, "Kunci berulang tidak dapat diturunkan dari known-plaintext"
    pt = bytes(b ^ key[i % len(key)] for i, b in enumerate(ct))
    return _flag(pt.decode("latin-1"))


def solve_13(ws: Path) -> str:
    pub = json.loads((ws / "public_key.json").read_text(encoding="utf-8"))
    assert pub["e"] == 3
    c = int((ws / "ciphertext.txt").read_text(encoding="utf-8").strip())
    lo, hi = 0, 1 << ((c.bit_length() + 2) // 3)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid**3 <= c:
            lo = mid
        else:
            hi = mid - 1
    assert lo**3 == c
    return _flag(lo.to_bytes((lo.bit_length() + 7) // 8, "big").decode("ascii"))


def solve_15(ws: Path) -> str:
    data = (ws / "disk.img").read_bytes()
    pos = 0
    while True:
        start = data.find(b"PK\x03\x04", pos)
        if start < 0:
            break
        pos = start + 4
        eocd = data.find(b"PK\x05\x06", start)
        if eocd < 0:
            continue
        cd_size, cd_offset = struct.unpack("<II", data[eocd + 12 : eocd + 20])
        comment_len = struct.unpack("<H", data[eocd + 20 : eocd + 22])[0]
        # Validasi offset central directory mengarah kembali ke local header ini.
        if eocd - cd_size - cd_offset != start:
            continue
        try:
            zf = zipfile.ZipFile(io.BytesIO(data[start : eocd + 22 + comment_len]))
            for name in zf.namelist():
                if name.endswith("flag.txt"):
                    payload = zf.read(name).decode("utf-8").strip()
                    if FLAG_RE.fullmatch(payload):
                        return payload
        except Exception:
            continue
    raise AssertionError("ZIP valid tidak ditemukan di disk image")


def solve_16(ws: Path) -> str:
    parts: dict[int, str] = {}
    for pkt in rdpcap(str(ws / "capture.pcap")):
        if DNSQR in pkt:
            qname = pkt[DNSQR].qname.decode("utf-8", "replace").rstrip(".")
            match = re.match(r"p(\d+)\.([a-z2-7]+)\.exfil\.lab\.invalid$", qname)
            if match:
                parts[int(match.group(1))] = match.group(2).upper()
    assert parts, "Tidak ada query DNS exfil"
    b32 = "".join(parts[k] for k in sorted(parts))
    b32 += "=" * (-len(b32) % 8)
    return _flag(base64.b32decode(b32).decode("utf-8"))


def solve_17(ws: Path) -> str:
    from urllib.parse import parse_qs, urlparse

    chunks = []
    for line in (ws / "access.log").read_text(encoding="utf-8").splitlines():
        m = re.match(r'(\S+) \S+ \S+ \[[^\]]+\] "(\S+) (\S+) [^"]+" (\d+)', line)
        if not m:
            continue
        ip, _method, target, status = m.groups()
        if ip == "203.0.113.77" and status == "200" and target.startswith("/uploads/shell.php"):
            query = parse_qs(urlparse(target).query)
            if "d" in query:
                chunks.append(query["d"][0])
    assert chunks
    b = "".join(chunks)
    b += "=" * (-len(b) % 4)
    return _flag(base64.urlsafe_b64decode(b).decode("utf-8"))


def solve_18(ws: Path) -> str:
    events = json.loads((ws / "security_events.json").read_text(encoding="utf-8"))["events"]
    candidates = []
    for event in events:
        if event.get("EventID") != 4688:
            continue
        cmd = event.get("CommandLine", "")
        m = re.search(r"-Enc(?:odedCommand)?\s+([A-Za-z0-9+/=]+)", cmd)
        if not m:
            continue
        try:
            decoded = base64.b64decode(m.group(1)).decode("utf-16le")
        except Exception:
            continue
        candidates.append(decoded)
    for text in candidates:
        found = FLAG_RE.search(text)
        if found:
            return found.group(0)
    raise AssertionError("Tidak ada flag pada decoded PowerShell command")


def solve_21(ws: Path) -> str:
    binary = ws / "license_check"
    data = binary.read_bytes()
    assert b"Lisensi valid" in data
    # Tabel target diobfuscate XOR 0x5A; cari kandidat flag di binary lalu uji ke target.
    binary.chmod(0o755)
    candidate = None
    for offset in range(len(data)):
        raw = data[offset : offset + 64]
        decoded = bytes(b ^ 0x5A for b in raw)
        match = FLAG_RE.match(decoded.decode("latin-1"))
        if match:
            candidate = match.group(0)
            break
    assert candidate, "Kandidat flag XOR 0x5A tidak ditemukan di binary"
    # Verifikasi lewat stdin juga (mode interaktif target).
    out = subprocess.run([str(binary)], input=candidate + "\n", capture_output=True, text=True, timeout=10)
    assert "Lisensi valid" in out.stdout
    out2 = subprocess.run([str(binary), candidate], capture_output=True, text=True, timeout=10)
    assert "Lisensi valid" in out2.stdout
    return candidate


def solve_22(ws: Path) -> str:
    raw = (ws / "verifier.pyc").read_bytes()
    code = marshal.loads(raw[16:])
    keys: list[str] = []

    def walk(c: types.CodeType) -> None:
        for const in c.co_consts:
            if isinstance(const, tuple) and len(const) > 20 and all(isinstance(x, int) for x in const):
                keys.append("".join(chr(x ^ 42) for x in const))
            elif isinstance(const, types.CodeType):
                walk(const)

    walk(code)
    flag = _flag(" ".join(keys))
    proc = subprocess.run([sys.executable, str(ws / "verifier.pyc")], input=flag + "\n", capture_output=True, text=True, timeout=10)
    assert "Akses diterima" in proc.stdout
    return flag


def solve_23(ws: Path) -> str:
    js = (ws / "invoice_update.js").read_text(encoding="utf-8")
    blob = re.search(r'_0x4a\s*=\s*"([0-9a-f]+)"', js)
    assert blob
    return _flag(bytes.fromhex(blob.group(1)).decode("utf-8"))


def solve_24(ws: Path) -> str:
    parts = []
    for line in (ws / "bash_history_svc_backup.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"echo\s+([A-Za-z0-9+/=]+)\s+>>\s+/tmp/\.cache_update\s*$", line.strip())
        if m:
            parts.append(m.group(1))
    assert parts
    return _flag(base64.b64decode("".join(parts)).decode("utf-8"))


def solve_25(ws: Path) -> str:
    data = (ws / "poster.png").read_bytes()
    assert data.startswith(b"\x89PNG\r\n\x1a\n")
    iend = data.find(b"IEND")
    assert iend > 0
    start = data.find(b"PK\x03\x04", iend + 8)
    assert start > 0
    zf = zipfile.ZipFile(io.BytesIO(data[start:]))
    return _flag(zf.read("secret/flag.txt").decode("utf-8"))


def solve_30(ws: Path) -> str:
    target = None
    for line in (ws / "hashes.txt").read_text(encoding="utf-8").splitlines():
        parts = line.split(":")
        if len(parts) >= 3 and parts[0] == "admin_keuangan":
            target = parts[2].strip()
            break
    assert target and len(target) == 64
    for word in (ws / "wordlist.txt").read_text(encoding="utf-8").splitlines():
        if hashlib.sha256(word.encode()).hexdigest() == target:
            return f"LKS{{{word}}}"
    raise AssertionError("Password tidak ditemukan di wordlist")


SOLVERS = {
    "11-crypto-vigenere-crib": solve_11,
    "12-crypto-xor-repeating": solve_12,
    "13-crypto-rsa-low-exponent": solve_13,
    "15-forensics-disk-carving": solve_15,
    "16-forensics-pcap-dns-exfil": solve_16,
    "17-forensics-web-log-timeline": solve_17,
    "18-forensics-windows-artifacts": solve_18,
    "21-re-license-binary": solve_21,
    "22-re-python-bytecode": solve_22,
    "23-defensive-phishing-script": solve_23,
    "24-defensive-webshell-ir": solve_24,
    "25-misc-stego-png-zip": solve_25,
    "30-misc-password-cracking": solve_30,
}


@pytest.mark.parametrize("cid", sorted(SOLVERS))
def test_offline_artifact_challenge(client, workspace_dir, cid):
    solver = SOLVERS[cid]
    base = _base_points(cid)
    ws = _prepare(client, cid, workspace_dir)
    flag = solver(ws)
    _submit(client, cid, flag, base)


GUIDED = {
    "27-boot2root-linux-cron": 'echo "cp /root/flag.txt /tmp/flag_out" > /opt/backup/run.sh\nsleep 60\ncat /tmp/flag_out\n',
    "28-boot2root-linux-sudo": "sudo less /root/flag.txt\n",
    "29-boot2root-windows-unquoted": "copy C:\\Users\\player\\evil.bat C:\\Program.exe\nsc start BackupSvc\ntype C:\\Temp\\flag.txt\n",
}


@pytest.mark.parametrize("cid", sorted(GUIDED))
def test_guided_simulator_challenge(client, workspace_dir, cid, tmp_path):
    script = GUIDED[cid]
    base = _base_points(cid)
    ws = _prepare(client, cid, workspace_dir)
    sim = ws / "boot2root_sim.py"
    assert sim.is_file()
    assert "simulator" in (ws / "README_GUIDED.md").read_text(encoding="utf-8").lower()
    script_file = tmp_path / "perintah.txt"
    script_file.write_text(script, encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(sim), "--script", str(script_file)],
        capture_output=True,
        text=True,
        timeout=20,
        cwd=str(tmp_path),
    )
    assert proc.returncode == 0, proc.stderr
    flag = _flag(proc.stdout)
    _submit(client, cid, flag, base)
