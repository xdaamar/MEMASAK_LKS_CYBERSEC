# Debrief — Analisis Skrip Phishing Inert

## Teknik defensif

Phishing modern membungkus payload dalam encoding sederhana (hex/base64/XOR) untuk
menghindari deteksi kata kunci. Analisis statis dengan regex dan decoder kecil cukup untuk
mengungkap payload tanpa risiko eksekusi. Selalu utamakan sandbox/VM terisolasi bila harus
menjalankan sampel.

## Mitigasi

- Kebijakan lampiran ketat dan detonasi otomatis.
- Pelatihan pengguna dan tombol lapor phishing.
- Pemeriksaan autentikasi email (SPF/DKIM/DMARC) — meski bukan solusi tunggal.
