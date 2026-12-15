# Walkthrough — Triase SUID & Capability

1. Dari `baseline.md`, allowlist SUID hanya `{passwd, sudo, su, mount, umount}`; capability
   `cap_setuid+ep` pada interpreter dilarang; file backup `/etc` dan skrip non-allowlist tidak
   boleh world-writable.

2. Cocokkan `inventory.csv`:

   | Path | Fakta | Kontrol | Status |
   |---|---|---|---|
   | `/usr/bin/passwd` | SUID, allowlist | C04 | compliant |
   | `/usr/bin/sudo` | SUID, allowlist | C05 | compliant |
   | `/usr/bin/nmap` | SUID, di luar allowlist | C01 | **non-compliant** |
   | `/usr/bin/python3` | `cap_setuid+ep` | C03 | **non-compliant** |
   | `/usr/local/bin/healthcheck.sh` | root, 0755, non-SUID | C06 | compliant |
   | `/etc/passwd.bak` | mode 0666 | C02 | **non-compliant** |
   | `/var/tmp/old.sh` | mode 0777 | C07 | **non-compliant** |
   | `/home/player/notes.txt` | file user biasa | C08 | compliant |

3. Susun flag:

   ```bash
   cat token_C01.txt token_C02.txt token_C03.txt token_C07.txt
   ```

   Bungkus hasilnya dengan `LKS{...}` lalu submit.

# Catatan mitigasi

- `nmap` ber-SUID dapat menjalankan perintah shell via opsi interaktif/NSE; cabut bit SUID.
- `cap_setuid+ep` pada `python3` setara root: `os.setuid(0)` dapat dipanggil dari skrip.
- `/etc/passwd.bak` mode 0666 dapat dimodifikasi user biasa; setel 0600 root:root.
- `/var/tmp/old.sh` mode 0777 dapat ditimpa siapa pun; pindahkan atau setel 0755 root:root.
