# Cerita

Tim keamanan memperoleh inventaris file dari host latihan yang diduga memiliki beberapa
temuan eskalasi hak akses. Sebelum menghapus apa pun, kamu harus menilainya terhadap
baseline agar tidak merusak layanan.

# Misi

1. Baca `baseline.md` (kontrol C01–C08).
2. Periksa setiap baris `inventory.csv` (path, owner, mode, SUID, capabilities).
3. Tandai kontrol yang **tidak sesuai baseline**.
4. Ambil `token_Cxx.txt` untuk setiap kontrol non-compliant dan gabungkan sesuai urutan ID.
5. Bungkus menjadi `LKS{...}` lalu submit.

# Berkas

- `baseline.md` — definisi delapan kontrol
- `inventory.csv` — inventaris file sintetis
- `token_C01.txt` … `token_C08.txt` — fragmen per kontrol (yang compliant adalah pengecoh)

# Ruang Lingkup Aman

Analisis statis terhadap CSV. Jangan menjalankan `nmap`, `python3` dengan capability, atau
mengubah izin file di mesinmu.
