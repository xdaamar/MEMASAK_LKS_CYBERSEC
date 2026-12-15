# Cerita

Bagian keuangan menerima email yang mengatasnamakan "HR Portal" dengan lampiran
`invoice_update.js`. Tim mencurigai phishing. Lampiran tersebut adalah skrip sintetis
**inert** (tidak membuat koneksi jaringan) yang disiapkan untuk latihan analisis statis.
Di dalamnya ada payload latihan yang disamarkan sebagai hex.

# Misi

1. Baca `email.eml` untuk mengidentifikasi indikator phishing.
2. Analisis `invoice_update.js` tanpa menjalankannya.
3. Temukan string hex tidak lazim dan pahami fungsi decode-nya.
4. Decode payload tersebut untuk memperoleh `LKS{...}` dan submit.

# Berkas

- `email.eml` — sampel email sintetis
- `invoice_update.js` — lampiran JS inert untuk analisis statis

# Ruang Lingkup Aman

Analisis statis saja. Jangan menjalankan kode lampiran atau membuka domain di dalamnya.
