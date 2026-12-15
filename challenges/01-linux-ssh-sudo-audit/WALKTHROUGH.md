# Walkthrough — Audit SSH & Sudo Server Absensi

1. Buka `baseline.md`. Ringkasan kontrol:

   | Kontrol | Kriteria lulus |
   |---|---|
   | C01 | `PermitRootLogin no` |
   | C02 | `PasswordAuthentication no` |
   | C03 | `MaxAuthTries <= 4` |
   | C04 | `X11Forwarding no` |
   | C05 | `AllowUsers` terdefinisi eksplisit |
   | C06 | User non-wheel tidak punya `NOPASSWD: ALL` |
   | C07 | `%wheel ALL=(ALL:ALL) ALL` |
   | C08 | `/usr/local/bin/backup.sh` tidak world-writable |

2. Periksa `sshd_config`:
   - `PermitRootLogin yes` → **C01 non-compliant**
   - `PasswordAuthentication yes` → **C02 non-compliant**
   - `MaxAuthTries 3` → C03 compliant
   - `X11Forwarding no` → C04 compliant
   - `AllowUsers admin` → C05 compliant

3. Periksa `sudoers`:
   - `%wheel ALL=(ALL:ALL) ALL` → C07 compliant
   - `magang ALL=(ALL) NOPASSWD: ALL` → **C06 non-compliant**

4. Periksa `permissions.txt`:
   - `-rwxrwxrwx root root ... /usr/local/bin/backup.sh` → **C08 non-compliant**

5. Susun flag dari fragmen kontrol non-compliant berurutan:

   ```bash
   python3 -c 'print("LKS{" + "".join(open(f"token_C{i}.txt").read().strip() for i in ("01","02","06","08")) + "}")'
   ```

   Atau sederhana: `cat token_C01.txt token_C02.txt token_C06.txt token_C08.txt`, lalu bungkus dengan `LKS{...}`.

6. Submit flag di halaman challenge. Buka debrief untuk menuliskan refleksi dan mitigasi.

# Mitigasi

- Nonaktifkan login root via SSH dan wajibkan kunci publik; pertimbangkan `AllowGroups`.
- Hapus `NOPASSWD: ALL` untuk user magang; berikan aturan spesifik per perintah bila perlu.
- Pastikan skrip operasional dimiliki root dengan mode 0755 dan direktori induknya tidak dapat ditulis user biasa.
