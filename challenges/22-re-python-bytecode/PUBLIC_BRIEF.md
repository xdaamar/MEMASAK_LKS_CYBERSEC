# Cerita

Sebuah skrip verifikasi kunci didistribusikan hanya dalam bentuk `verifier.pyc`. Pengembang
mengira bytecode cukup untuk menyembunyikan logika. Kamu diminta memverifikasi seberapa
mudah kunci akses dipulihkan dari berkas ini.

# Misi

1. Unduh `verifier.pyc` dan `README.txt`.
2. Jalankan verifier untuk melihat perilakunya.
3. Muat code object dari berkas dan periksa konstanta serta bytecode fungsi `check`.
4. Balikkan transformasi untuk memperoleh kunci akses.
5. Kunci akses tersebut sama dengan flag `LKS{...}` yang di-submit.

# Berkas

- `verifier.pyc` — bytecode Python tanpa sumber
- `README.txt` — cara menjalankan

# Ruang Lingkup Aman

Analisis statis dan eksekusi lokal atas berkas sintetis. Jangan menyerang layanan lain.
