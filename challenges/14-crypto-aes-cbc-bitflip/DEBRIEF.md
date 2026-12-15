# Debrief — AES-CBC Bit-Flipping

## Inti serangan

CBC menyediakan kerahasiaan tetapi bukan integritas. Penyerang aktif yang bisa mengubah IV
(karena IV dikirim bersama ciphertext) dapat mengubah blok plaintext pertama secara
terkontrol. Di sini perubahan 5 byte cukup untuk menaikkan peran menjadi admin.

## Mitigasi

- AEAD (AES-GCM) mengikat ciphertext dan IV/nonce dengan tag autentikasi.
- Jika CBC harus dipakai, gunakan Encrypt-then-MAC dengan kunci terpisah dan verifikasi MAC
  sebelum dekripsi.
- Rancang token otorisasi server-side (mis. session store) alih-alih membawa peran di token
  terenkripsi tanpa integritas.
