# Debrief — Steganografi PNG: Arsip setelah IEND

## Teknik

Format PNG mendefinisikan akhir gambar dengan chunk `IEND`. Decoder gambar umumnya berhenti
membaca di situ, sehingga data yang ditempel setelahnya tidak memengaruhi tampilan. Penyerang
memanfaatkan ini untuk menyembunyikan arsip, skrip, atau data sensitif dalam berkas yang
tampak biasa.

## Mitigasi

- Re-encode gambar di server (hapus metadata dan trailing data).
- Periksa struktur file dan ukuran wajar.
- DLP untuk mendeteksi data keluar lewat gambar/arsip.
