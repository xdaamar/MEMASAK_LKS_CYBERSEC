# Cerita

Gateway dokumen sekolah melayani unduhan berkas publik melalui parameter `name`, misalnya
`GET /api/files?name=welcome.txt`. Tim menaruh berkas konfigurasi rahasia di direktori
privat layanan. Apakah parameter itu cukup aman?

# Misi

1. Jalankan lab dan catat `target_url`.
2. Unduh `welcome.txt` dan `panduan.txt` melalui endpoint.
3. Perhatikan bagaimana path dibentuk, lalu coba keluar dari direktori publik dengan `../`.
4. Temukan berkas flag di direktori privat layanan dan submit.

# Berkas Publik

- `README.txt`, `welcome.txt`, `panduan.txt` (juga tersedia lewat tombol unduh di panel Lab).

# Ruang Lingkup Aman

Hanya target loopback lab ini. Tujuan latihan adalah membaca berkas flag sintetis, bukan
menjelajahi filesystem host.
