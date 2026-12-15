# Cerita

Sebuah sekolah memiliki workstation lab yang akan dipakai ujian praktik. Tim audit
mengekspor konfigurasi layanan, registry, akun, dan firewall ke berkas teks. Tidak ada
koneksi ke mesin Windows nyata—semua data sintetis.

# Misi

1. Pelajari delapan kontrol di `baseline.md`.
2. Periksa `services_export.json`, `registry_export.reg`, `accounts_export.txt`, dan `firewall_export.json`.
3. Tentukan kontrol yang **tidak sesuai baseline**.
4. Gabungkan fragmen `token_Cxx.txt` untuk kontrol non-compliant sesuai urutan ID.
5. Bungkus menjadi `LKS{...}` dan submit.

# Berkas

- `baseline.md` — kontrol C01–C08
- `services_export.json` — status layanan (`RemoteRegistry`, `WinDefend`, `Spooler`)
- `registry_export.reg` — nilai SMB1, EnableLUA, RDP/NLA
- `accounts_export.txt` — status akun lokal
- `firewall_export.json` — status profil firewall
- `token_C01.txt` … `token_C08.txt` — fragmen per kontrol

# Ruang Lingkup Aman

Cukup gunakan pembaca teks/JSON. Jangan mengubah registry atau layanan di perangkatmu.
