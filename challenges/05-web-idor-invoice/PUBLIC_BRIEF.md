# Cerita

Portal Tiket Magang sekolah punya fitur profil berisi ringkasan tagihan. Peserta hanya
melihat profilnya sendiri, tetapi tim keamanan menduga endpoint API tidak memeriksa
kepemilikan objek. Bendahara menyimpan catatan audit internal di profilnya.

# Misi

1. Klik **Mulai Lab** pada halaman challenge. Platform menjalankan layanan Flask lokal di
   `127.0.0.1` dengan port dinamis; `target_url` muncul di panel Lab.
2. Unduh `README.txt` untuk ringkasan endpoint (sudah ditampilkan juga di panel).
3. Login memakai akun demo `peserta` / `peserta123` melalui `POST /api/login` (JSON).
4. Eksplorasi `/api/me` dan `/api/profile/<id>`.
5. Temukan catatan bendahara dan ambil flag.

# Endpoint

- `POST /api/login` — JSON `{"username": "...", "password": "..."}`; mengatur cookie sesi `sid`.
- `GET /api/me` — profil sesi aktif.
- `GET /api/profile/<id>` — profil pengguna berdasarkan ID numerik.

# Ruang Lingkup Aman

Hanya target loopback milik lab ini. Jangan memindai port lain atau jaringan sekolah.
