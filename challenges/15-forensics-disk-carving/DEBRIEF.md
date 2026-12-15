# Debrief — Carving Arsip dari Citra Disk

## Konsep

File carving memulihkan data berdasarkan signature/struktur tanpa metadata filesystem.
ZIP lokal file header `PK\x03\x04` menjadi penanda awal; ekstraksi dapat dilakukan dengan
membaca central directory atau mencoba membuka potongan dari offset kandidat. Decoy
mengingatkan bahwa tidak semua signature adalah bukti yang relevan.

## Mitigasi

- Terapkan kebijakan retensi dan klasifikasi data.
- Gunakan enkripsi at-rest; tanpa kunci, carved data tidak terbaca.
- Latih tim IR menggunakan tool carving dan verifikasi integritas bukti (hash).
