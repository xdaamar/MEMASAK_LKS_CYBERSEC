# Debrief — Password Cracking dengan Wordlist

## Pelajaran

SHA-256 adalah fungsi hash cepat yang dirancang untuk integritas, bukan penyimpanan password.
Tanpa salt dan faktor biaya, penyerang dapat menguji miliaran kandidat per detik dengan GPU.
Wordlist kecil di lab ini cukup untuk menemukan token yang lemah/berasal dari ruang hex
terbatas.

## Mitigasi

- Gunakan KDF lambat (Argon2id disarankan) dengan salt unik.
- MFA dan deteksi credential stuffing.
- Jangan memakai kembali password di layanan lain; gunakan password manager.
- Saat kebocoran terjadi: reset semua password terdampak dan audit akses.
