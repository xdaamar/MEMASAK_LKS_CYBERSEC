# Cerita

Sistem login internal madrasah menyimpan catatan administratif di tabel pengguna. Pengembang
membangun query login dengan menggabungkan string input langsung ke SQL. Tugasmu
membuktikan dampaknya dengan masuk sebagai admin.

# Misi

1. Jalankan lab dan catat `target_url`.
2. Pahami endpoint `POST /api/login` (JSON atau form: `username`, `password`).
3. Uji injeksi pada field username untuk melewati pengecekan password.
4. Dapatkan field `note` milik admin yang memuat flag.

# Akun demo

`peserta` / `peserta123` untuk melihat perilaku normal.

# Ruang Lingkup Aman

Target hanya layanan sintetis di `127.0.0.1` milik lab ini.
