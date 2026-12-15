# Debrief — XOR Berulang

## Inti

Meng-XOR plaintext dengan kunci pendek berulang identik dengan one-time pad yang memakai
ulang kunci—patah total bila ada known plaintext. Di sini kunci 8 byte langsung terlihat dari
prefix 23 byte.

## Refleksi

- Kenali pola ciphertext yang berulang/statistik untuk mendeteksi XOR sederhana.
- Selalu gunakan primitif kriptografi yang teruji dan terautentikasi, bukan konstruksi sendiri.
