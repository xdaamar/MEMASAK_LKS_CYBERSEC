"""Builder lab digital forensics offline (15–18)."""

from __future__ import annotations

import base64
import io
import json
import zipfile

from .common import BuildContext


def _zip_bytes(entries: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return buffer.getvalue()


def build_15(ctx: BuildContext) -> None:
    decoy_zip = _zip_bytes({"README.txt": "Arsip lama: bukan data yang dicari.\n"})
    real_zip = _zip_bytes(
        {
            "arsip/flag.txt": ctx.flag + "\n",
            "arsip/catatan.txt": "Backup log bulanan server srv-absensi.lab.invalid\n",
        }
    )
    random_part = ctx.rng.randbytes(70000)
    mid = ctx.rng.randbytes(20000)
    image = bytearray()
    image += b"DISKIMG-SYNTHETIC\x00\x00\x00\x00" + random_part
    image += b"\n[deleted] laporan_lama.zip\n" + decoy_zip
    image += b"\n" + mid + b"\n[deleted] arsip_rahasia.zip\n"
    image += real_zip
    ctx.write_bytes("disk.img", bytes(image))


def build_16(ctx: BuildContext) -> None:
    from scapy.all import DNS, DNSQR, IP, UDP, Ether, wrpcap

    b32 = base64.b32encode(ctx.flag.encode("utf-8")).decode("ascii").rstrip("=")
    chunks = [b32[i : i + 16].lower() for i in range(0, len(b32), 16)]
    packets = []
    timestamp = 1773300000.0
    decoy_queries = [
        "portal.lab.invalid.",
        "cdn.lab.invalid.",
        "absensi.lab.invalid.",
        "mail.lab.invalid.",
        "portal.lab.invalid.",
    ]
    seq = 0
    for i, qname in enumerate(decoy_queries):
        pkt = (
            Ether(src="02:00:00:00:00:11", dst="02:00:00:00:00:53")
            / IP(src="10.10.0.23", dst="10.10.0.53")
            / UDP(sport=40000 + i, dport=53)
            / DNS(rd=1, qd=DNSQR(qname=qname))
        )
        pkt.time = timestamp + seq
        packets.append(pkt)
        seq += 1
    for i, chunk in enumerate(chunks, start=1):
        qname = f"p{i:02d}.{chunk}.exfil.lab.invalid."
        pkt = (
            Ether(src="02:00:00:00:00:11", dst="02:00:00:00:00:53")
            / IP(src="10.10.0.23", dst="10.10.0.53")
            / UDP(sport=41000 + i, dport=53)
            / DNS(rd=1, qd=DNSQR(qname=qname))
        )
        pkt.time = timestamp + seq
        packets.append(pkt)
        seq += 1
    for i, qname in enumerate(["portal.lab.invalid.", "cdn.lab.invalid."]):
        pkt = (
            Ether(src="02:00:00:00:00:11", dst="02:00:00:00:00:53")
            / IP(src="10.10.0.23", dst="10.10.0.53")
            / UDP(sport=42000 + i, dport=53)
            / DNS(rd=1, qd=DNSQR(qname=qname))
        )
        pkt.time = timestamp + seq
        packets.append(pkt)
        seq += 1
    out = ctx.private / "_capture.pcap"
    wrpcap(str(out), packets)
    ctx.write_bytes("capture.pcap", out.read_bytes())
    out.unlink(missing_ok=True)


def build_17(ctx: BuildContext) -> None:
    encoded = base64.urlsafe_b64encode(ctx.flag.encode("utf-8")).decode("ascii")
    chunks = [encoded[i : i + 14] for i in range(0, len(encoded), 14)]
    while len(chunks) < 3:
        chunks.append("")
    attacker = "203.0.113.77"
    benign = "10.10.4.12"
    noise_ip = "198.51.100.50"
    lines = []
    t = 0

    def add(ip: str, method: str, path: str, status: int, size: int) -> None:
        nonlocal t
        t += 1
        sec = t % 60
        minute = 9 + (t // 60)
        lines.append(
            f'{ip} - - [12/Mar/2026:{minute:02d}:{sec:02d}:10 +0700] "{method} {path} HTTP/1.1" {status} {size} "-" "Mozilla/5.0"'
        )

    for _ in range(8):
        add(benign, "GET", "/index.php", 200, 5120)
    add(benign, "GET", "/jadwal.php", 200, 3200)
    add(benign, "POST", "/login.php", 302, 0)

    add(attacker, "GET", "/robots.txt", 200, 48)
    add(attacker, "GET", "/.env", 404, 153)
    add(attacker, "GET", "/admin/", 403, 210)
    add(attacker, "POST", "/upload.php", 200, 96)
    add(attacker, "GET", "/uploads/shell.php?c=id", 200, 88)
    for chunk in chunks:
        add(attacker, "GET", f"/uploads/shell.php?d={chunk}", 200, 120)
    add(attacker, "GET", "/uploads/shell.php?c=rm+-f+%2Ftmp%2Flog", 200, 0)

    for _ in range(6):
        add(benign, "GET", "/index.php", 200, 5120)
    add(noise_ip, "GET", "/uploads/shell.php", 404, 153)
    add(noise_ip, "GET", "/uploads/shell.php?d=decoy", 404, 153)
    add(benign, "GET", "/jadwal.php", 200, 3200)
    add(noise_ip, "GET", "/index.php", 200, 5120)
    add(benign, "POST", "/login.php", 302, 0)

    ctx.write_text("access.log", "\n".join(lines))
    ctx.write_text(
        "README_IR.txt",
        "Log akses web server srv-sekolah.lab.invalid (sintetis).\n"
        "Tugas: identifikasi IP penyerang dari rangkaian request mencurigakan,\n"
        "lalu rekonstruksi data yang dieksfiltrasi melalui parameter pada request tersebut.\n",
    )


def build_18(ctx: BuildContext) -> None:
    script = (
        "$t = '" + ctx.flag + "'; "
        "$env:TEMP + '\\' + ($t.Substring(4,4)) | Out-Null; Write-Output $t"
    )
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    events = {
        "source": "synthetic-windows-security-export (offline)",
        "host": "WIN-FINANCE01.lab.invalid",
        "events": [
            {"EventID": 4624, "time": "2026-03-12T09:01:10Z", "Account": "petugas", "LogonType": 2, "IpAddress": "10.10.2.15"},
            {"EventID": 4625, "time": "2026-03-12T09:12:44Z", "Account": "admin", "LogonType": 3, "IpAddress": "10.10.2.99"},
            {"EventID": 4688, "time": "2026-03-12T09:15:02Z", "Account": "petugas", "NewProcessName": "C:\\Windows\\System32\\cmd.exe", "CommandLine": "cmd.exe /c whoami"},
            {
                "EventID": 4688,
                "time": "2026-03-12T09:17:31Z",
                "Account": "petugas",
                "NewProcessName": "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
                "CommandLine": f"powershell.exe -NoP -NonI -W Hidden -Enc {encoded}",
            },
            {"EventID": 4104, "time": "2026-03-12T09:17:32Z", "ScriptBlock": "Write-Output $t", "Note": "sebagian log script block terpotong"},
            {"EventID": 1102, "time": "2026-03-12T09:19:05Z", "Account": "petugas", "Message": "Audit log cleared"},
        ],
    }
    ctx.write_text("security_events.json", json.dumps(events, indent=2))
    ctx.write_text(
        "powershell_history.txt",
        "Get-Process\ndir C:\\Users\\petugas\nGet-ChildItem C:\\Windows\\Temp\n# tidak ada perintah mencurigakan di history interaktif\n",
    )
