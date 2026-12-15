# Cerita

Sebuah aplikasi latihan memakai RSA "textbook" tanpa padding untuk mengenkripsi token.
Kunci publik dan ciphertext tersedia. Eksponennya kecil, dan pesan aslinya jauh lebih pendek
daripada modulus.

# Misi

1. Baca `public_key.json` (n, e) dan `ciphertext.txt` (c).
2. Pahami hubungan c = m^e mod n ketika m^e < n.
3. Pulihkan m tanpa memfaktorkan n.
4. Ubah m menjadi byte (big-endian) untuk mendapatkan flag, lalu submit.

# Berkas

- `public_key.json` — modulus n (basis 10), eksponen e, catatan skema
- `ciphertext.txt` — ciphertext dalam desimal

# Ruang Lingkup Aman

Latihan offline; tidak perlu menyerang layanan.
