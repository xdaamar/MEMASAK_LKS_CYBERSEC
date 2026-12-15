# Debrief — IDOR Portal Tiket Magang

## Inti kerentanan

IDOR (Insecure Direct Object Reference) / BOLA terjadi ketika server mengandalkan
parameter dari klien (ID) tanpa memeriksa apakah sesi yang terautentikasi berhak
mengakses objek tersebut. Di sini autentikasi berjalan, tetapi otorisasi objek tidak ada.

## Cara menguji dengan aman

Buat dua akun dengan hak setara, catat objek milik masing-masing, lalu coba akses
silang. Di lab ini hanya ada satu akun demo, sehingga ID tetangga menjadi bukti.

## Mitigasi

- Object-level authorization di setiap endpoint, bukan hanya di UI.
- Gunakan identifier acak (UUID) untuk mengurangi enumerasi, tetapi tetap wajib cek akses.
- Uji otomatis dengan skenario "user A mengakses resource user B harus 403/404".
