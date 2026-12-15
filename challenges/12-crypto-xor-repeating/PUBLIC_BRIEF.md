# Cerita

Sebuah berkas laporan internal dikirim dalam bentuk biner ter-XOR dengan kunci pendek yang
diulang. Kamu tahu setiap laporan selalu diawali header tetap yang tersimpan di
`known_prefix.txt`. Di dalam laporan ada token latihan.

# Misi

1. Baca `known_prefix.txt` (byte awal plaintext) dan periksa `ciphertext.bin`.
2. Pulihkan kunci berulang dengan meng-XOR byte awal ciphertext dengan prefix.
3. Dekripsi seluruh ciphertext dan ekstrak `LKS{...}`.
4. Submit flag.

# Berkas

- `ciphertext.bin` — data terenkripsi XOR
- `known_prefix.txt` — prefix plaintext yang diketahui

# Ruang Lingkup Aman

Latihan offline; cukup Python.
