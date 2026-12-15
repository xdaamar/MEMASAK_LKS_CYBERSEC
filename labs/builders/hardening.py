"""Builder lab hardening (01–04): audit offline dengan fragmen token per kontrol."""

from __future__ import annotations

import json

from .common import BuildContext

CHECK_IDS = [f"C{i:02d}" for i in range(1, 9)]


def _write_fragments(ctx: BuildContext, noncompliant: list[str]) -> None:
    ordered = sorted(noncompliant)
    token = ctx.token
    n = len(ordered)
    if n < 2:
        raise ValueError("Butuh minimal 2 kontrol non-compliant")
    base, rem = divmod(len(token), n)
    sizes = [base + (1 if i < rem else 0) for i in range(n)]
    offset = 0
    chunk_by_id: dict[str, str] = {}
    for cid, size in zip(ordered, sizes):
        chunk_by_id[cid] = token[offset : offset + size]
        offset += size
    for check_id in CHECK_IDS:
        if check_id in chunk_by_id:
            fragment = chunk_by_id[check_id]
        else:
            length = sizes[0]
            fragment = ctx.rng_hex(length)
            while fragment in chunk_by_id.values():
                fragment = ctx.rng_hex(length)
        ctx.write_text(f"token_{check_id}.txt", fragment)


def _base_and_tokens(ctx: BuildContext, baseline: str, files: dict[str, str], noncompliant: list[str]) -> None:
    ctx.write_text("baseline.md", baseline)
    for name, content in files.items():
        ctx.write_text(name, content)
    _write_fragments(ctx, noncompliant)


def build_01(ctx: BuildContext) -> None:
    baseline = """# Baseline Hardening — srv-absensi.lab.invalid

Periksa delapan kontrol di bawah ini (C01–C08) terhadap konfigurasi server.
Hanya kontrol yang **TIDAK sesuai baseline** yang dipakai.

- C01 — SSH: `PermitRootLogin` wajib `no`.
- C02 — SSH: `PasswordAuthentication` wajib `no`.
- C03 — SSH: `MaxAuthTries` maksimal 4.
- C04 — SSH: `X11Forwarding` wajib `no`.
- C05 — SSH: `AllowUsers` wajib didefinisikan secara eksplisit.
- C06 — Sudo: user biasa di luar grup wheel tidak boleh memiliki `NOPASSWD: ALL`.
- C07 — Sudo: grup `%wheel` diizinkan `ALL=(ALL:ALL) ALL`.
- C08 — File: `/usr/local/bin/backup.sh` tidak boleh world-writable.
"""
    sshd = """# Konfigurasi SSH server srv-absensi.lab.invalid (snapshot audit)
Port 2222
PermitRootLogin yes
PasswordAuthentication yes
PubkeyAuthentication yes
MaxAuthTries 3
X11Forwarding no
AllowUsers admin
UsePAM yes
"""
    sudoers = """# /etc/sudoers (snapshot audit)
Defaults env_reset
Defaults use_pty
%wheel ALL=(ALL:ALL) ALL
magang ALL=(ALL) NOPASSWD: ALL
"""
    permissions = """# Output audit izin file sensitif
-rwxr-xr-x root root 2201 /usr/local/bin/backup.sh
-rwsr-xr-x root root 68232 /usr/bin/passwd
-rw-r--r-- root root  1442 /etc/ssh/sshd_config
"""
    # Catatan: baris permissions di atas sengaja tidak konsisten dengan C08? Tidak:
    # baseline C08 memeriksa world-writable; kita buat backup.sh world-writable di sini.
    permissions = permissions.replace(
        "-rwxr-xr-x root root 2201 /usr/local/bin/backup.sh",
        "-rwxrwxrwx root root 2201 /usr/local/bin/backup.sh",
    )
    _base_and_tokens(
        ctx,
        baseline,
        {"sshd_config": sshd, "sudoers": sudoers, "permissions.txt": permissions},
        ["C01", "C02", "C06", "C08"],
    )


def build_02(ctx: BuildContext) -> None:
    baseline = """# Baseline Triase SUID & Permission — host latihan

Evaluasi delapan kontrol (C01–C08) berdasarkan `inventory.csv`.

- C01 — Binary SUID di luar allowlist `{passwd, sudo, su, mount, umount}` tidak diizinkan.
- C02 — File backup di `/etc` tidak boleh world-writable.
- C03 — Capability `cap_setuid+ep` pada interpreter (python/perl/bash) tidak diizinkan.
- C04 — `/usr/bin/passwd` SUID root sesuai allowlist.
- C05 — `/usr/bin/sudo` SUID root sesuai allowlist.
- C06 — Script operasional non-SUID milik root mode 0755 dianggap aman.
- C07 — Script selain allowlist tidak boleh world-writable.
- C08 — File biasa milik user di direktori home bukan temuan eskalasi.
"""
    inventory = """path,owner,group,mode,suid,capabilities,notes
/usr/bin/passwd,root,root,4755,true,,standard
/usr/bin/sudo,root,root,4755,true,,standard
/usr/bin/nmap,root,root,4755,true,,legacy scanner
/usr/bin/python3,root,root,0755,false,cap_setuid+ep,interpreter
/usr/local/bin/healthcheck.sh,root,root,0755,false,,internal
/etc/passwd.bak,root,root,0666,false,,backup
/var/tmp/old.sh,root,root,0777,false,,migration
/home/player/notes.txt,player,player,0644,false,,user file
"""
    _base_and_tokens(ctx, baseline, {"inventory.csv": inventory}, ["C01", "C02", "C03", "C07"])


def build_03(ctx: BuildContext) -> None:
    baseline = """# Baseline Hardening Windows — offline export (bukan live Windows)

Evaluasi delapan kontrol (C01–C08) dari export layanan, registry, akun, dan firewall.

- C01 — Layanan `RemoteRegistry` harus Stopped/Disabled.
- C02 — Layanan `WinDefend` harus Running.
- C03 — SMBv1 harus nonaktif (`SMB1 = 0` pada LanmanServer\\Parameters).
- C04 — UAC `EnableLUA` harus 1.
- C05 — Akun `Guest` harus nonaktif.
- C06 — Windows Firewall aktif pada profil Domain, Private, dan Public.
- C07 — Akun `Administrator` bawaan harus nonaktif.
- C08 — RDP wajib NLA (`UserAuthentication = 1`).
"""
    services = {
        "export": "synthetic-offline",
        "services": [
            {"name": "RemoteRegistry", "display": "Remote Registry", "state": "Running", "start_type": "Automatic"},
            {"name": "WinDefend", "display": "Microsoft Defender Antivirus Service", "state": "Running", "start_type": "Automatic"},
            {"name": "Spooler", "display": "Print Spooler", "state": "Running", "start_type": "Automatic"},
        ],
    }
    registry = """Windows Registry Editor Version 5.00

[HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Services\\LanmanServer\\Parameters]
"SMB1"=dword:00000001

[HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\System]
"EnableLUA"=dword:00000000

[HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Control\\Terminal Server]
"fDenyTSConnections"=dword:00000000

[HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Control\\Terminal Server\\WinStations\\RDP-Tcp]
"UserAuthentication"=dword:00000001
"""
    accounts = """account,enabled,last_logon,notes
Administrator,false,never,built-in admin
Guest,true,2026-01-02 08:15,synthetic account
petugas,true,2026-03-11 09:00,helpdesk
"""
    firewall = {
        "export": "synthetic-offline",
        "profiles": [
            {"name": "Domain", "enabled": True},
            {"name": "Private", "enabled": True},
            {"name": "Public", "enabled": True},
        ],
    }
    _base_and_tokens(
        ctx,
        baseline,
        {
            "services_export.json": json.dumps(services, indent=2),
            "registry_export.reg": registry,
            "accounts_export.txt": accounts,
            "firewall_export.json": json.dumps(firewall, indent=2),
        },
        ["C01", "C03", "C04", "C05"],
    )


def build_04(ctx: BuildContext) -> None:
    baseline = """# Baseline Active Directory — offline posture export (sintetis)

Evaluasi delapan kontrol (C01–C08) dari export pengguna, grup, ACL, dan GPO.

- C01 — Akun layanan ber-SPN tidak boleh berpassword < 14 karakter dan tidak boleh never-expires.
- C02 — Hak DCSync (Replicating Directory Changes + All) hanya untuk Domain Admins/DC.
- C03 — User tidak boleh `DontReqPreauth=true` (AS-REP roastable).
- C04 — User tidak boleh `PasswordNotRequired=true`.
- C05 — Domain Admins maksimal 2 akun istimewa bernama jelas.
- C06 — SMB signing wajib pada Domain Controller.
- C07 — Guest harus nonaktif.
- C08 — Password `krbtgt` berumur < 180 hari.
"""
    users = {
        "export": "synthetic-offline",
        "users": [
            {"sam": "svc_backup", "spn": ["backup/srv01.lab.invalid"], "password_length": 8, "password_never_expires": True, "dont_req_preauth": False, "password_not_required": False, "enabled": True},
            {"sam": "legacy_app", "spn": [], "password_length": 18, "password_never_expires": False, "dont_req_preauth": True, "password_not_required": False, "enabled": True},
            {"sam": "svc_print", "spn": [], "password_length": 16, "password_never_expires": False, "dont_req_preauth": False, "password_not_required": True, "enabled": True},
            {"sam": "adm_damar", "spn": [], "password_length": 20, "password_never_expires": False, "dont_req_preauth": False, "password_not_required": False, "enabled": True},
            {"sam": "Administrator", "spn": [], "password_length": 22, "password_never_expires": False, "dont_req_preauth": False, "password_not_required": False, "enabled": True},
            {"sam": "Guest", "spn": [], "password_length": 0, "password_never_expires": True, "dont_req_preauth": False, "password_not_required": False, "enabled": False},
        ],
    }
    groups = {
        "export": "synthetic-offline",
        "groups": {
            "Domain Admins": ["Administrator", "adm_damar"],
            "Helpdesk_Tier2": ["petugas1", "petugas2"],
            "Backup Operators": ["svc_backup"],
        },
    }
    acls = {
        "export": "synthetic-offline",
        "acls": [
            {"principal": "Domain Admins", "object": "DC=lab,DC=invalid", "rights": ["Replicating Directory Changes", "Replicating Directory Changes All"]},
            {"principal": "Helpdesk_Tier2", "object": "DC=lab,DC=invalid", "rights": ["Replicating Directory Changes", "Replicating Directory Changes All"]},
            {"principal": "svc_backup", "object": "DC=lab,DC=invalid", "rights": ["Read"]},
        ],
    }
    gpo = """# Ringkasan GPO & posture (synthetic offline)
SMB signing (Domain Controller): Required
krbtgt password age (days): 45
Kerberos RC4 encryption for service accounts: enabled (risk noted separately)
LDAP signing: Required
"""
    _base_and_tokens(
        ctx,
        baseline,
        {
            "users_export.json": json.dumps(users, indent=2),
            "groups_export.json": json.dumps(groups, indent=2),
            "acls_export.json": json.dumps(acls, indent=2),
            "gpo_export.txt": gpo,
        },
        ["C01", "C02", "C03", "C04"],
    )
