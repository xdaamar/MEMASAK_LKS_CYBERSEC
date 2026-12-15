# Walkthrough — Timeline Log Web

1. Lihat pola request mencurigakan:

   ```bash
   grep -n "shell.php" access.log
   ```

   Terlihat `203.0.113.77` melakukan `POST /upload.php`, lalu `GET /uploads/shell.php?c=id`,
   beberapa `GET /uploads/shell.php?d=...`, dan `rm -f /tmp/log`. IP `198.51.100.50`
   mengakses `shell.php` dengan status 404 (noise).

2. Rekonstruksi:

   ```python
   import base64, re
   from urllib.parse import urlparse, parse_qs
   parts = []
   pat = re.compile(r'^(?P<ip>\S+) \S+ \S+ \[[^\]]+\] "(?P<method>\S+) (?P<path>\S+) [^"]+" (?P<status>\d+)')
   for line in open("access.log"):
       m = pat.match(line)
       if not m or m.group("ip") != "203.0.113.77" or m.group("status") != "200":
           continue
       url = urlparse(m.group("path"))
       if "/uploads/shell.php" not in url.path:
           continue
       qs = parse_qs(url.query)
       if "d" in qs:
           parts.append(qs["d"][0])
   blob = "".join(parts)
   blob += "=" * (-len(blob) % 4)
   print(base64.urlsafe_b64decode(blob).decode())
   ```

   Hasilnya adalah `LKS{...}`. Submit flag.

# Mitigasi

- Validasi upload dan simpan berkas di luar webroot tanpa izin eksekusi.
- Hapus `shell.php` dan lakukan rotasi kredensial yang pernah digunakan server.
- Kirim log ke SIEM terpusat; buat alert untuk upload diikuti akses file baru.
- Selidiki bagaimana penyerang mendapatkan akses awal (celah upload).
