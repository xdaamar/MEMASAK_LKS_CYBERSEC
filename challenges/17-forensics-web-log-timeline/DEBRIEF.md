# Debrief — Timeline Log Web & Webshell

## Pelajaran analisis

Log mentah mengandung noise. Analis harus mengikuti timeline: reconnaissance → upload →
eksekusi → eksfiltrasi. Status HTTP membantu membedakan percobaan gagal (404) dari bukti
nyata (200). Parameter `d` membawa potongan base64url yang harus diurutkan berdasarkan waktu.

## Mitigasi

- Kontrol upload: ekstensi/MIME allowlist, rename, simpan di object storage, nonaktifkan
  eksekusi di direktori upload.
- WAF danaturan korelasi: `POST upload.php` diikuti `GET /uploads/<baru>` dalam waktu singkat.
- Logging immutable/terpusat dan retensi yang cukup untuk investigasi.
