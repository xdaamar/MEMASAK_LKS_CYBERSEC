"""Builder lab defensive (23–24) dan misc (25, 30)."""

from __future__ import annotations

import base64
import hashlib
import io
import zipfile

from .common import BuildContext


def _zip_bytes(entries: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return buffer.getvalue()


def build_23(ctx: BuildContext) -> None:
    hex_blob = ctx.flag.encode("utf-8").hex()
    js = f"""// SIMULASI SKRIP PHISHING (INERT) — hanya teks latihan untuk analisis statis.
// JANGAN dijalankan di mesin nyata. Tidak ada koneksi jaringan yang dibuat oleh berkas ini.
var cfg = {{ endpoint: "hxxp://update-portal.invalid/collect", stage: "invoice_update" }};
var _0x4a = "{hex_blob}";
function _dec(_h) {{
  var out = "";
  for (var i = 0; i < _h.length; i += 2) {{
    out += String.fromCharCode(parseInt(_h.substr(i, 2), 16));
  }}
  return out;
}}
function _stage() {{
  // Konten yang "disiapkan" oleh skrip ini adalah flag latihan.
  return _dec(_0x4a);
}}
// _stage tidak dipanggil otomatis; berkas ini inert dan tidak memiliki kode jaringan aktif.
"""
    email = """From: "HR Portal" <hr@portal-karir.invalid>
To: "Keuangan Sekolah" <keuangan@sekolah.invalid>
Subject: Update Rekening Vendor — Lampiran Invoice
Date: Thu, 12 Mar 2026 08:40:12 +0700
MIME-Version: 1.0
Content-Type: multipart/mixed; boundary="synthetic-boundary"

--synthetic-boundary
Content-Type: text/plain; charset="utf-8"

Yth. Bagian Keuangan,

Mohon periksa lampiran invoice_update.js untuk pembaruan rekening vendor.
Balas segera sebelum jam 12.00.

Salam,
Tim HR Portal (domain sintetis .invalid)
--synthetic-boundary
Content-Type: application/javascript; name="invoice_update.js"
Content-Disposition: attachment; filename="invoice_update.js"

Lihat lampiran terpisah invoice_update.js (berkas teks inert untuk latihan analisis statis).
--synthetic-boundary--
"""
    ctx.write_text("invoice_update.js", js)
    ctx.write_text("email.eml", email)


def build_24(ctx: BuildContext) -> None:
    encoded = base64.b64encode(ctx.flag.encode("utf-8")).decode("ascii")
    chunks = [encoded[i : i + 14] for i in range(0, len(encoded), 14)]
    while len(chunks) < 3:
        chunks.append("")
    history = [
        "cd /var/backups",
        "ls -la",
        "cat /etc/os-release | head -2",
        ("echo " + chunks[0] + " >> /tmp/.cache_update"),
        "echo 'backup selesai' >> /var/log/backup.log",
        ("echo " + chunks[1] + " >> /tmp/.cache_update"),
        "ps aux | grep backup",
        ("echo " + chunks[2] + " >> /tmp/.cache_update"),
        "base64 -d /tmp/.cache_update > /tmp/staged.bin",
        "rm -f /tmp/.cache_update",
        "exit",
    ]
    auth = """Mar 12 09:02:11 srv-bak sshd[2201]: Failed password for invalid user admin from 198.51.100.23 port 51022 ssh2
Mar 12 09:02:14 srv-bak sshd[2201]: Failed password for invalid user admin from 198.51.100.23 port 51026 ssh2
Mar 12 09:02:19 srv-bak sshd[2201]: Failed password for invalid user root from 198.51.100.23 port 51030 ssh2
Mar 12 09:05:40 srv-bak sshd[2201]: Failed password for svc_backup from 198.51.100.23 port 51110 ssh2
Mar 12 09:06:12 srv-bak sshd[2201]: Accepted password for svc_backup from 198.51.100.23 port 51144 ssh2
Mar 12 09:06:12 srv-bak sshd[2201]: pam_unix(sshd:session): session opened for user svc_backup by (uid=0)
Mar 12 09:20:01 srv-bak CRON[2288]: pam_unix(cron:session): session opened for user root
Mar 12 10:11:05 srv-bak sshd[2300]: Accepted publickey for petugas from 10.10.5.12 port 42022 ssh2
"""
    ticket = """# Tiket Insiden IR-2026-014 (sintetis)

Server: srv-bak.lab.invalid
Waktu deteksi: 12 Mar 2026 10:00 WIB
Ringkasan: Terdeteksi login jarak jauh ke akun layanan backup dari alamat eksternal
sintetis (rentang dokumentasi 198.51.100.0/24). Shell history akun tersebut diekspor
ke berkas bash_history_svc_backup.txt. Diduga ada data yang dipindahkan bertahap
ke direktori sementara sebelum dihapus.

Tugas analis:
1. Pastikan akun mana yang dikompromikan (lihat auth.log).
2. Rekonstruksi data yang distaging lewat shell history akun tersebut.
3. Laporkan flag hasil rekonstruksi.
"""
    ctx.write_text("bash_history_svc_backup.txt", "\n".join(history))
    ctx.write_text("auth.log", auth)
    ctx.write_text("incident_ticket.md", ticket)


def build_25(ctx: BuildContext) -> None:
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (480, 240), (20, 32, 26))
    draw = ImageDraw.Draw(img)
    draw.rectangle((24, 24, 456, 216), outline=(242, 163, 58), width=4)
    draw.rectangle((48, 140, 432, 190), fill=(44, 61, 51))
    draw.text((58, 60), "POSTER OSIS 2026", fill=(238, 244, 239))
    draw.text((58, 88), "Dapur LKS Cyber — sintetis", fill=(164, 181, 169))
    draw.text((58, 156), "poster_osis_2026.png", fill=(242, 163, 58))
    for i in range(0, 480, 24):
        draw.point((i, (i * 7) % 240), fill=(87, 209, 138))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    payload = _zip_bytes({"secret/flag.txt": ctx.flag + "\n"})
    ctx.write_bytes("poster.png", buffer.getvalue() + payload)


def build_30(ctx: BuildContext) -> None:
    token = ctx.token
    base_words = [
        "sekolah", "sekolah123", "sekolah2026", "prakerin", "prakerin2026", "osis", "osis2026",
        "kelas", "kelas10", "kelas11", "kelas12", "guru", "guru2026", "siswa", "siswa2026",
        "perpustakaan", "labkom", "labkom2026", "ujian", "ujian2026", "rahasia", "rahasia123",
    ]
    words: list[str] = list(base_words)
    decoy_tokens = [ctx.rng_hex(24) for _ in range(6)]
    words.extend(decoy_tokens)
    words.append(token)
    # Tambahkan kandidat kata umum lain secara deterministik, lalu acak.
    extra = [
        "admin", "admin123", "password", "password123", "qwerty", "12345678", "welcomes",
        "indonesia", "merdeka", "pancasila", "dapur", "dapur2026", "lks", "lks2026",
        "cyber", "cyber2026", "keamanan", "jaringan", "server", "backup", "backup2026",
        "finance", "keuangan", "bendahara", "bendahara2026", "tu", "tu2026", "kepsek",
        "kepsek2026", "waka", "waka2026", "kurikulum", "kesiswaan", "sarpras", "humas",
        "bimbingan", "bk2026", "tatausaha", "operator", "operator2026", "dapodik",
        "ruang guru", "canteen", "kantin", "kantin2026", "mars", "mars2026", "pramuka",
        "paskibra", "pmr", "ekskul", "lomba", "juara", "prestasi", "prestasi2026",
        "belajar", "belajar2026", "latihan", "latihan2026", "tryout", "tryout2026",
        "semangat", "sukses", "sukses2026", "juara1", "juara2", "juara3", "rahasia2026",
        "kunci", "kunci2026", "kode", "kode2026", "akses", "akses2026", "login", "login2026",
        "sandi", "sandi2026", "akun", "akun2026", "user", "user2026", "admin2026",
        "root", "toor", "letmein", "welcome", "welcome1", "abc123", "iloveyou", "monkey",
        "dragon", "master", "sunshine", "princess", "football", "baseball", "shadow",
        "superman", "michael", "jennifer", "hunter", "trustno1", "passw0rd", "P@ssw0rd",
        "s3kolah2026", "s3kolah", "smk", "smk2026", "lks2026jaya", "juara_lks", "timlks",
        "tim_lks", "dapur_lks", "dapurlks", "memasak", "bara", "bara2026", "rempah",
        "rempah2026", "garam", "garam2026", "merica", "merica2026", "kecap", "kecap2026",
    ]
    for word in extra:
        if word not in words:
            words.append(word)
    ctx.rng.shuffle(words)
    ctx.write_text("wordlist.txt", "\n".join(words))

    def h(value: str) -> str:
        return hashlib.sha256(value.encode("utf-8")).hexdigest()

    lines = [
        f"admin_keuangan:sha256:{h(token)}",
        f"operator_dapodik:sha256:{h('prakerin2026')}",
        f"guru_tik:sha256:{h('labkom2026')}",
        f"bendahara:sha256:{h('kantin2026')}",
        f"kepala_sekolah:sha256:{h('prestasi2026')}",
    ]
    ctx.write_text("hashes.txt", "\n".join(lines))
    ctx.write_text(
        "README.txt",
        "Dua akun dengan password terlemah menjadi target prioritas; fokus pada akun\n"
        "admin_keuangan. Hash memakai SHA-256 tanpa salt/gangguan (format username:sha256:hash).\n"
        "Flag adalah LKS{<password_admin_keuangan>}.\n",
    )
