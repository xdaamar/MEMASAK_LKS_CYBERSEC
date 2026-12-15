"""Builder lab Boot2Root (27–29): simulator offline jujur + panduan VM opsional."""

from __future__ import annotations

from .common import BuildContext


def _obfuscate(ctx: BuildContext) -> list[int]:
    return [ord(ch) ^ 0x5A for ch in ctx.flag]


def _read_template(ctx: BuildContext, name: str) -> str:
    return (ctx.root / "labs" / "simulators" / name).read_text(encoding="utf-8")


def _write_common_readme(ctx: BuildContext, scenario: str) -> None:
    ctx.write_text(
        "README_GUIDED.md",
        f"""# {scenario}

> **Label jujur:** challenge ini memakai **simulator offline** (Python) yang meniru
> pemeriksaan izin dan jalur eskalasi secara deterministik. Ini **bukan VM Linux/Windows
> nyata** dan tidak menjalankan perintah istimewa di host. Flag platform diperoleh dari
> jalur simulator ini.

## Cara menjalankan

```bash
python3 boot2root_sim.py                     # mode interaktif
python3 boot2root_sim.py --script perintah.txt
```

Di dalam simulator tersedia perintah `help`. Semua state hilang saat proses keluar
(kembali ke kondisi awal). Panduan VM (`VM_GUIDE.md`) bersifat pengayaan opsional.
""",
    )


def build_27(ctx: BuildContext) -> None:
    config = {
        "title": "Boot2Root Linux 1 — target.lab.invalid (simulasi cron)",
        "mode": "cron",
        "flag_xor": _obfuscate(ctx),
        "files": {
            "/etc/crontab": {
                "owner": "root",
                "mode": 0o644,
                "content": "SHELL=/bin/sh\nPATH=/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin\n* * * * * root /opt/backup/run.sh\n",
            },
            "/opt/backup/run.sh": {
                "owner": "root",
                "mode": 0o777,
                "content": "#!/bin/sh\n# backup harian (script lama)\ncp /var/backups/arsip.tar /tmp/ 2>/dev/null\n",
            },
            "/var/backups/arsip.tar": {
                "owner": "root",
                "mode": 0o644,
                "content": "arsip sintetis 2026\n",
            },
            "/root/flag.txt": {"owner": "root", "mode": 0o600, "content": "__FLAG__"},
            "/home/player/README.txt": {
                "owner": "player",
                "mode": 0o644,
                "content": "Host latihan: target.lab.invalid\nKamu login sebagai player. Tujuan: baca /root/flag.txt.\nPeriksa layanan terjadwal dan izin file.\n",
            },
            "/etc/passwd": {
                "owner": "root",
                "mode": 0o644,
                "content": "root:x:0:0:root:/root:/bin/sh\nplayer:x:1000:1000:player:/home/player:/bin/sh\n",
            },
            "/usr/bin/sudo": {"owner": "root", "mode": 0o4755, "suid": True, "content": "ELF sudo (synthetic)"},
            "/usr/bin/passwd": {"owner": "root", "mode": 0o4755, "suid": True, "content": "ELF passwd (synthetic)"},
            "/bin/sh": {"owner": "root", "mode": 0o755, "content": "ELF sh (synthetic)"},
        },
    }
    template = _read_template(ctx, "linux_sim.py.tmpl")
    ctx.write_text("boot2root_sim.py", template.replace("__CONFIG__", repr(config)))
    _write_common_readme(ctx, "Boot2Root Linux 1 — Cron Script Writable (simulasi offline)")
    ctx.write_text(
        "VM_GUIDE.md",
        """# Panduan VM Opsional — Boot2Root Linux 1 (pengayaan)

> Opsional. Flag platform diverifikasi dari simulator offline. Panduan ini untuk latihan
> tambahan di VM milikmu sendiri dengan flag latihan terpisah.

## Lingkungan aman
- Gunakan VirtualBox/Proxmox dengan VM Ubuntu Server 24.04, jaringan **host-only/NAT
  tanpa port-forward ke internet publik**, dan snapshot sebelum eksperimen.
- Jangan arahkan teknik ini ke sistem lain.

## Pola latihan yang sama
1. Buat user `player` dan file `/root/flag.txt` berisi flag latihan buatanmu sendiri.
2. Buat `/opt/backup/run.sh` milik root dengan mode `0777` dan isi backup sederhana.
3. Tambahkan cron root `/etc/crontab`: `* * * * * root /opt/backup/run.sh`.
4. Login sebagai `player`, audit izin file, perbaiki skrip/hentikan cron, lalu verifikasi
   dampak dengan flag latihanmu.
5. Snapshot rollback setelah selesai.

## Mitigasi yang dilatih
- Script yang dieksekusi root tidak boleh writable oleh user lain (mode 0755, owner root).
- Gunakan direktori backup yang hanya dapat ditulis root dan verifikasi integritas script.
""",
    )


def build_28(ctx: BuildContext) -> None:
    config = {
        "title": "Boot2Root Linux 2 — target2.lab.invalid (simulasi sudo)",
        "mode": "sudo_less",
        "flag_xor": _obfuscate(ctx),
        "files": {
            "/root/flag.txt": {"owner": "root", "mode": 0o600, "content": "__FLAG__"},
            "/home/player/notes.txt": {
                "owner": "player",
                "mode": 0o644,
                "content": "Catatan: admin bilang ada salah konfigurasi pada izin sudo user player.\nCoba lihat perintah apa yang boleh dijalankan tanpa password.\n",
            },
            "/etc/sudoers": {
                "owner": "root",
                "mode": 0o440,
                "content": "Defaults env_reset\nplayer ALL=(root) NOPASSWD: /usr/bin/less\n",
            },
            "/var/log/syslog": {
                "owner": "root",
                "mode": 0o644,
                "content": "Mar 12 09:00:01 target2 CRON[100]: session opened\nMar 12 09:05:12 target2 sshd[122]: Accepted publickey for player\n",
            },
            "/usr/bin/sudo": {"owner": "root", "mode": 0o4755, "suid": True, "content": "ELF sudo (synthetic)"},
            "/usr/bin/less": {"owner": "root", "mode": 0o755, "content": "ELF less (synthetic pager)"},
            "/usr/bin/passwd": {"owner": "root", "mode": 0o4755, "suid": True, "content": "ELF passwd (synthetic)"},
            "/bin/sh": {"owner": "root", "mode": 0o755, "content": "ELF sh (synthetic)"},
        },
    }
    template = _read_template(ctx, "linux_sim.py.tmpl")
    ctx.write_text("boot2root_sim.py", template.replace("__CONFIG__", repr(config)))
    _write_common_readme(ctx, "Boot2Root Linux 2 — Sudo Pager (simulasi offline)")
    ctx.write_text(
        "VM_GUIDE.md",
        """# Panduan VM Opsional — Boot2Root Linux 2 (pengayaan)

> Opsional. Flag platform diverifikasi dari simulator offline.

## Lingkungan aman
- VM Ubuntu Server 24.04 di VirtualBox/Proxmox, host-only network, snapshot awal.
- Gunakan password latihan unik; jangan pakai kredensial host.

## Pola latihan yang sama
1. Buat user `player` dan flag latihan di `/root/flag.txt` (mode 0600).
2. Tambahkan aturan sudoers `player ALL=(root) NOPASSWD: /usr/bin/less`.
3. Uji `sudo -l` sebagai player dan pelajari mengapa pager dapat membaca file lain.
4. Perbaiki sudoers: batasi argumen spesifik atau hapus aturan; verifikasi ulang.
5. Rollback snapshot.

## Mitigasi yang dilatih
- Hindari memberi sudo NOPASSWD pada program serbaguna (pager/editor/interpreter).
- Terapkan prinsip least privilege dan audit `sudo -l` berkala.
""",
    )


def build_29(ctx: BuildContext) -> None:
    config = {
        "title": "Boot2Root Windows — WIN-TARGET.lab.invalid (simulasi unquoted service)",
        "flag_xor": _obfuscate(ctx),
        "files": {
            r"C:\Users\player\README.txt": {
                "content": "Host latihan: WIN-TARGET.lab.invalid\nKamu login sebagai target\\player.\nTujuan: baca C:\\Windows\\System32\\flag.txt (hanya SYSTEM).\nPeriksa layanan dan konfigurasi path-nya.\n",
                "profile": "user",
            },
            r"C:\Users\player\Desktop\catatan.txt": {
                "content": "Layanan BackupSvc dijalankan oleh SYSTEM saat startup.\nTim IT memasangnya terburu-buru bulan lalu.\n",
                "profile": "user",
            },
            r"C:\Users\player\evil.bat": {
                "content": "@echo off\r\ncopy C:\\Windows\\System32\\flag.txt C:\\Temp\\flag.txt\r\n",
                "profile": "user",
            },
            r"C:\Windows\System32\flag.txt": {"content": "__FLAG__", "profile": "system"},
            r"C:\Program Files\Backup Tool\backup.exe": {
                "content": "MZ (synthetic backup service binary)",
                "profile": "user",
            },
            r"C:\Windows\System32\cmd.exe": {"content": "MZ (synthetic cmd)", "profile": "user"},
        },
        "services": {
            "BackupSvc": {
                "display": "Backup Tool Service",
                "binary_path": r"C:\Program Files\Backup Tool\backup.exe",
                "start_type": "AUTO_START",
                "state": "STOPPED",
            },
            "WinDefend": {
                "display": "Microsoft Defender Antivirus Service",
                "binary_path": r"C:\ProgramData\Microsoft\Windows Defender\MsMpEng.exe",
                "start_type": "AUTO_START",
                "state": "RUNNING",
            },
            "Spooler": {
                "display": "Print Spooler",
                "binary_path": r"C:\Windows\System32\spoolsv.exe",
                "start_type": "AUTO_START",
                "state": "RUNNING",
            },
        },
    }
    template = _read_template(ctx, "windows_sim.py.tmpl")
    ctx.write_text("boot2root_sim.py", template.replace("__CONFIG__", repr(config)))
    _write_common_readme(ctx, "Boot2Root Windows — Unquoted Service Path (simulasi offline)")
    ctx.write_text(
        "VM_GUIDE.md",
        """# Panduan VM Opsional — Boot2Root Windows (pengayaan)

> Opsional. Flag platform diverifikasi dari simulator offline. VM tidak dijalankan
> otomatis oleh platform dan tidak diklaim terverifikasi di lingkungan test.

## Lingkungan aman
- Gunakan Windows 11 Evaluation/Windows Server Evaluation di VirtualBox/Proxmox dengan
  host-only adapter dan snapshot bersih. Jangan ekspos RDP ke jaringan publik.
- Gunakan akun/flag latihan buatan sendiri.

## Pola latihan yang sama
1. Buat folder `C:\\Program Files\\Backup Tool\\backup.exe` (dummy) dan service
   `BackupSvc` dengan `sc create BackupSvc binPath= "C:\\Program Files\\Backup Tool\\backup.exe"`.
2. Beri user `player` hak menulis di root `C:\\` (sengaja salah konfigurasi).
3. Amati `sc qc BackupSvc`, `icacls`, lalu pelajari mengapa path tanpa tanda kutip dapat
   memilih binary lain di `C:\\Program.exe` saat service dijalankan sebagai SYSTEM.
4. Perbaiki: kutip path layanan atau pindahkan binary ke path tanpa spasi dan batasi ACL.
""",
    )
