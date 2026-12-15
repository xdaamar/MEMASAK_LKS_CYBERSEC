# Debrief — Vigenère dengan Crib Header

## Mengapa runtuh

Vigenere menambahkan kunci berulang ke plaintext. Bila penyerang mengetahui atau menduga
sebagian plaintext (crib) pada posisi yang diketahui, ia dapat mengurangi ciphertext dengan
crib untuk memperoleh kunci pada posisi tersebut. Kunci pendek akan terlihat berulang dan
seluruh pesan dapat didekripsi.

## Refleksi

- Panjang kunci bukan jaminan keamanan jika ada crib panjang dan kunci berulang.
- Keamanan modern membutuhkan cipher terautentikasi dan nonce unik, bukan kerahasiaan algoritma.
