# Cerita

Buku tamu sekolah dapat diisi siapa saja, dan admin meninjau pesan melalui halaman `/admin`
di belakang layanan lab. Admin juga memiliki bot yang mau membuka `/admin` saat kamu menekan
tombol laporan. Sayangnya, konten tamu ditampilkan tanpa escaping.

# Misi

1. Jalankan lab dan catat `target_url`.
2. Pelajari alur: `POST /api/guestbook` (JSON `author`, `content`) menyimpan pesan,
   `POST /api/report` memicu bot mengunjungi `/admin`.
3. Siapkan listener HTTP di mesinmu sendiri (mis. `127.0.0.1:9000`) untuk menangkap request.
4. Buat payload XSS yang membaca `document.cookie` dan mengirimkannya ke listener.
5. Simpan payload ke buku tamu, jalankan listener, lalu panggil `/api/report`.
6. Ambil flag dari log listener dan submit.

# Catatan teknis

- Bot memakai Chromium/Playwright lokal dan hanya membuka `http://127.0.0.1:<port lab>/admin`.
- Jalankan listener di `127.0.0.1`, bukan `0.0.0.0`, agar tetap lokal.

# Ruang Lingkup Aman

Hanya lab ini dan listener milikmu. Jangan menyerang browser atau layanan lain.
