# Cerita

Layanan token sesi lama memakai AES-128-CBC tanpa pemeriksaan integritas. Token yang
dikeluarkan selalu berformat 32 byte: blok pertama `role=guest;;;;;;`, blok kedua
`scope=read_only!`. Endpoint `/api/flag` memberi flag bila plaintext diawali `role=admin`.
Kunci enkripsi tidak kamu ketahui, tetapi IV dikirim bersama ciphertext.

# Misi

1. Jalankan lab dan panggil `GET /api/token` untuk memperoleh `iv` dan `ciphertext` (hex).
2. Pahami bagaimana perubahan pada IV memengaruhi blok plaintext pertama.
3. Ciptakan IV baru sehingga blok pertama menjadi `role=admin`, tanpa mengubah ciphertext.
4. Kirim ke `/api/flag` (`iv` dan `ciphertext` sebagai query atau JSON) dan submit flag.

# Endpoint

- `GET /api/token` → `{iv, ciphertext, cipher}` (hex)
- `GET/POST /api/flag?iv=<hex>&ciphertext=<hex>`

# Ruang Lingkup Aman

Hanya layanan lab loopback dengan kunci sintetis.
