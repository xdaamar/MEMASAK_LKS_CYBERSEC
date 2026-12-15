# Cerita

Portal sekolah punya fitur URL Preview untuk menampilkan ringkasan halaman. Demi keamanan,
pengembang membatasi egress hanya ke loopback dan menambahkan header internal
`X-Internal-Client` pada setiap request yang dibuat fetcher. Sayangnya ada endpoint metadata
internal yang mempercayai header itu.

# Misi

1. Jalankan lab dan catat `target_url` (mis. `http://127.0.0.1:<port>`).
2. Coba akses langsung `/internal/metadata`—perhatikan responsnya.
3. Gunakan `POST /api/fetch` JSON `{"url": "..."}` untuk mengarahkan fetcher ke endpoint internal.
4. Ambil flag dari respons dan submit.

# Berkas

- `README.txt` — ringkasan endpoint

# Ruang Lingkup Aman

Hanya target lab loopback ini. Jangan mengarahkan fetcher ke alamat di luar 127.0.0.1 atau jaringan sekolah.
