# Debrief — Incident Response: Staging Data via Shell History

## Alur investigasi

1. **Identifikasi** — auth.log menunjukkan brute-force lalu login sukses dari IP eksternal.
2. **Korelasi** — periksa riwayat shell akun yang sama.
3. **Rekonstruksi** — penyerang memecah payload base64 menjadi beberapa `echo >>` ke file
   sementara, lalu menggabungkannya dan menghapus file asal. History tetap menyimpan
   potongannya.

## Mitigasi

- Hardening SSH, akun layanan non-interaktif, least privilege.
- Logging terpusat + EDR untuk mendeteksi staging di `/tmp`.
- Rencana IR: isolasi host, rotasi kredensial, analisis persistensi, dan pelajaran pasca-insiden.
