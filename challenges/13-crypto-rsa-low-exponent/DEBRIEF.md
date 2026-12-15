# Debrief — RSA Textbook dengan Eksponen Rendah

## Mengapa runtuh

Pada RSA, ciphertext `c = m^e mod n`. Bila `m^e < n`, operasi modulo tidak pernah terpicu
sehingga `c = m^e` di bilangan bulat biasa. Dengan `e=3`, akar kubik eksak langsung
mengembalikan `m` tanpa perlu memfaktorkan `n`.

## Mitigasi

- Padding OAEP menambah keacakan dan memastikan pesan terpetakan ke bilangan yang
  tampak acak di seluruh rentang modulus, mematahkan serangan akar langsung.
- Untuk kebutuhan modern, pertimbangkan skema hybrid atau enkripsi kurva elips.
