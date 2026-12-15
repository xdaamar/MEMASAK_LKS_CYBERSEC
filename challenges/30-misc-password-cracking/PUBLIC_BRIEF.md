# Cerita

Sebuah sekolah kehilangan daftar password akun operasional setelah kebocoran basis data
latihan. Yang tersisa hanyalah hash SHA-256 tanpa salt untuk beberapa akun dan sebuah
wordlist yang beredar. Tim ingin membuktikan akun mana yang paling rentan.

# Misi

1. Baca `README.txt` dan `hashes.txt` (format `username:sha256:hash`).
2. Fokus pada akun `admin_keuangan` sesuai arahan README.
3. Cocokkan hash-nya dengan setiap kandidat di `wordlist.txt`.
4. Password yang cocok menjadi isi flag `LKS{<password>}`—bungkus dan submit.

# Berkas

- `hashes.txt` — hash SHA-256 akun sintetis
- `wordlist.txt` — kandidat password (termasuk pengecoh)
- `README.txt` — arahan singkat

# Ruang Lingkup Aman

Latihan offline dengan data sintetis. Jangan memakai kandidat password ini di layanan nyata.
