# Cerita

Aplikasi internal sekolah memakai pemeriksa lisensi kecil. Kode sumber tidak tersedia dan
binary sudah di-strip. Tim keamanan ingin tahu kode lisensi apa yang dianggap valid—bukan
untuk membajak, melainkan untuk memverifikasi bahwa mekanismenya tidak rapuh.

# Misi

1. Unduh `license_check` dan `README.txt`.
2. Jalankan binary untuk melihat perilaku (ingat: binary hanya membaca input; kamu dapat
   menjalankannya di workspace lab).
3. Analisis binary: cari panjang yang diharapkan dan bagaimana input dibandingkan.
4. Balikkan obfuscation untuk memulihkan kode lisensi.
5. Kode lisensi tersebut berbentuk `LKS{...}`—gunakan juga sebagai flag yang di-submit.

# Berkas

- `license_check` — binary ELF x86_64 ter-strip
- `README.txt` — cara menjalankan

# Ruang Lingkup Aman

Analisis dan eksekusi binary sintetis di workspace lab. Jangan menjalankan input di luar konteks lab.
