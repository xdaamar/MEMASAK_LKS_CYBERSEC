# Cerita

Web server sekolah `srv-sekolah.lab.invalid` diduga disusupi. Kamu menerima `access.log`
sintetis dan catatan singkat dari tim IR. Ada beberapa IP di log; salah satunya aktif
menyisipkan webshell dan mengeksfiltrasi data secara bertahap lewat query string.

# Misi

1. Baca `README_IR.txt` dan `access.log`.
2. Identifikasi IP penyerang dari pola request (bukan sekadar satu request gagal).
3. Temukan data yang dikirim melalui parameter request berstatus sukses.
4. Gabungkan potongan sesuai urutan waktu, decode, dan ambil `LKS{...}`.
5. Submit flag.

# Berkas

- `access.log` — log akses web Combined Log Format (sintetis)
- `README_IR.txt` — konteks singkat investigasi

# Ruang Lingkup Aman

Analisis teks offline. Jangan melakukan request ke alamat IP di dalam log.
