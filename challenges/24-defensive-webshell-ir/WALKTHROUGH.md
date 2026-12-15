# Walkthrough — Incident Response: Shell History

1. Dari `auth.log`, terlihat beberapa failed password dari `198.51.100.23` diikuti
   `Accepted password for svc_backup from 198.51.100.23`. Akun terkompromi: `svc_backup`.

2. Rekonstruksi dari `bash_history_svc_backup.txt`:

   ```python
   import base64, re
   parts = []
   for line in open("bash_history_svc_backup.txt"):
       m = re.match(r"echo\s+([A-Za-z0-9+/=]+)\s+>>\s+/tmp/\.cache_update\s*$", line.strip())
       if m:
           parts.append(m.group(1))
   blob = "".join(parts)
   print(base64.b64decode(blob).decode())
   ```

   Tiga perintah echo yang cocok digabung lalu di-base64-decode menghasilkan `LKS{...}`.
   Submit flag.

3. Perhatikan juga perintah `rm -f /tmp/.cache_update` — penghapusan jejak setelah data
   dipindahkan ke `/tmp/staged.bin`.

# Mitigasi

- Nonaktifkan login password SSH; wajibkan kunci dan MFA untuk akses administratif.
- Akun layanan (`svc_backup`) tidak boleh bisa login shell interaktif — gunakan `nologin`
  atau akun terkelola dengan hak minimal.
- Terapkan rate limit/fail2ban untuk brute-force SSH dan kirim auth.log ke SIEM.
- Monitoring pembuatan file di `/tmp` dan perintah `base64 -d`/`echo >>` oleh akun layanan.
- Rotasi kredensial `svc_backup` dan periksa persistensi (cron, authorized_keys, systemd).
