# Debrief — Stored XSS Buku Tamu

## Rantai serangan

1. Penyerang menyimpan data yang berisi markup/JS (stored).
2. Korban berpangkat admin membuka halaman yang merender data tanpa encoding.
3. Skrip berjalan dalam origin aplikasi, sehingga dapat membaca cookie non-HttpOnly dan
   mengirimnya ke server penyerang.

Di lab ini listener ada di loopback dan flag sintetis; di dunia nyata korban bisa kehilangan
seluruh sesi.

## Mitigasi

- Context-aware output encoding (HTML, atribut, JS, URL).
- Cookie `HttpOnly` mencegah akses `document.cookie`.
- CSP membatasi eksekusi skrip inline dan pengiriman data ke origin tak dikenal.
- Jangan pernah menganggap input "hanya dari pengguna internal" sebagai aman.
