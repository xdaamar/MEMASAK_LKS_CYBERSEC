# Cerita

Aplikasi pembuatan invoice memiliki fitur "preview template" agar staf bisa mengatur format
pesan. Pengembang memakai `render_template_string` dari Jinja2 langsung atas input pengguna.
Flag lab disimpan sebagai variabel environment `LAB_FLAG` di proses layanan.

# Misi

1. Jalankan lab dan catat `target_url`.
2. Kirim template uji ke `POST /api/preview` JSON `{"template": "..."}`.
3. Pastikan ekspresi template dievaluasi.
4. Cari jalur dari objek template Jinja2 ke `os.environ` dan baca `LAB_FLAG`.
5. Submit flag.

# Konteks template

Variabel yang disediakan aplikasi: `nama`, `layanan`, `tahun`.

# Ruang Lingkup Aman

Hanya target lab loopback ini. Tujuan latihan adalah membaca nilai environment sintetis, bukan
menjalankan perintah berbahaya di host.
