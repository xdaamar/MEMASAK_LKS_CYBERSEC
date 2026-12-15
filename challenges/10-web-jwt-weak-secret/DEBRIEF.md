# Debrief — JWT HS256 dengan Secret Lemah

## Pelajaran

JWT bukan enkripsi; header dan payload hanya base64url yang bisa dibaca siapa saja.
Keamanan token HS256 bergantung sepenuhnya pada kerahasiaan dan entropi secret. Secret dari
kamus dapat dipecahkan offline dengan cepat tanpa terdeteksi server.

## Mitigasi

- Secret minimal 256-bit acak; rotasi dan jangan commit ke repositori.
- Gunakan kunci asimetris bila verifikasi perlu dilakukan banyak layanan.
- Validasi semua klaim (exp, nbf, iss, aud) dan tetap lakukan otorisasi di server.
- Pantau token dengan `alg: none` atau tanda tangan tidak valid.
