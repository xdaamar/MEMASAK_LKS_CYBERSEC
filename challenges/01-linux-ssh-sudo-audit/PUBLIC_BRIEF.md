# Cerita

Kamu diminta membantu tim TI sekolah melakukan audit hardening pada server absensi
`srv-absensi.lab.invalid`. Berkas yang tersedia adalah snapshot konfigurasi (bukan
konfigurasi host asli). Tim sudah menetapkan baseline delapan kontrol (C01–C08).

# Misi

1. Baca `baseline.md` untuk memahami delapan kontrol.
2. Periksa `sshd_config`, `sudoers`, dan `permissions.txt`.
3. Tentukan kontrol yang **tidak sesuai baseline**.
4. Untuk setiap kontrol non-compliant, ambil isi berkas `token_Cxx.txt` yang sesuai.
5. Gabungkan fragmen tersebut **sesuai urutan ID kontrol** (bukan urutan penemuan), lalu bungkus menjadi `LKS{...}`.
6. Kirim flag melalui form Submit di halaman challenge.

# Berkas

- `baseline.md` — definisi kontrol C01–C08
- `sshd_config` — snapshot konfigurasi SSH
- `sudoers` — snapshot kebijakan sudo
- `permissions.txt` — hasil audit izin file sensitif
- `token_C01.txt` … `token_C08.txt` — fragmen token per kontrol (fragmen pada kontrol compliant adalah pengecoh)

# Ruang Lingkup Aman

Semua data bersifat sintetis dan offline. Cukup gunakan editor teks, `cat`, `grep`, atau skrip kecil.
